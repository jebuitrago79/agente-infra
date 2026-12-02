# Despliegue en AWS EC2

**Servicio:** Amazon EC2 (máquina virtual Ubuntu en AWS) con Docker Compose.
**Objetivo:** el bot corre 24/7 en la nube, sin depender de tu PC, y sigue funcionando el día de la sustentación.
**Tiempo estimado:** 45–60 minutos.

## Arquitectura del despliegue

```
 Tu PC ──SSH (puerto 22, solo tu IP)──► EC2 t3.medium (Ubuntu 24.04)
                                         └─ Docker Compose
                                              ├─ contenedor "infrabot"
                                              │    ├─ bot (long polling) ──HTTPS saliente──► api.telegram.org
                                              │    ├─ agente ─────────────HTTPS saliente──► Gemini API (chat)
                                              │    ├─ Chroma (en disco: ./data/chroma)
                                              │    └─ embeddings de la pregunta ──red interna──┐
                                              └─ contenedor "ollama" (bge-m3, CPU) ◄────────────┘
```

- **Sin puertos de entrada:** con long polling el bot es el que llama a Telegram, y Ollama no publica puertos. El grupo de seguridad solo abre el 22 (SSH) para tu IP.
- **Volúmenes:** el corpus, la base vectorial y las trazas viven en la EC2 (`./data`, `./traces`), y el modelo de Ollama en un volumen de Docker. Si los contenedores se reconstruyen, nada se pierde.
- **`restart: unless-stopped`:** si la EC2 se reinicia o algo falla, Docker vuelve a levantar ambos contenedores.
- **Por qué hay Ollama en la EC2:** cada pregunta se convierte en embedding con el mismo modelo con el que se indexó el corpus (bge-m3). Ver `APROVISIONAMIENTO.md`.

## Antes de empezar (checklist)

- [ ] En tu PC, `python scripts/verificar_entorno.py` dice **Todo listo**.
- [ ] Tienes cuenta de AWS con créditos o tarjeta, y acceso a la consola.
- [ ] Tienes cuenta de GitHub.
- [ ] Sabes dónde está tu `.env`. Lo vas a copiar a la EC2, pero **nunca a GitHub**.

---

## Paso 1. Sube el código a GitHub (repositorio privado)

En tu PC, en la terminal de VS Code, desde la carpeta `agente-infra`:

```powershell
git status                 # NO deben aparecer .env, privado/ ni ningún .pem
gh repo create agente-infra --private --source . --push
```

Si no tienes `gh`: crea el repositorio **privado** en github.com → New repository (sin README), y luego:
```powershell
git remote add origin https://github.com/<tu-usuario>/agente-infra.git
git push -u origin main
```

**Comprueba en github.com** que el repositorio dice *Private* y que no aparecen `.env` ni la carpeta `privado/`.

## Paso 2. Protege la cuenta de AWS

1. Consola de AWS → **Billing and Cost Management → Budgets → Create budget**. Elige un presupuesto mensual de USD 20 con alerta por correo al 80 %.
2. Arriba a la derecha, elige la región **us-east-1 (N. Virginia)**, la misma de los laboratorios del curso.

## Paso 3. Lanza la instancia EC2

**EC2 → Instances → Launch instances:**

| Campo | Valor |
|---|---|
| Name | `infrabot` |
| AMI | **Ubuntu Server 24.04 LTS** (64-bit x86) |
| Instance type | **t3.medium** (2 vCPU, 4 GB). Ollama con bge-m3 necesita ~1,5 GB y el agente ~1 GB, así que la t3.small (2 GB) se queda corta. En cuentas con **plan gratuito** (que no permiten t3.medium) usa **c7i-flex.large** (2 vCPU, 4 GB) o **m7i-flex.large** (2 vCPU, 8 GB), ambos *Free tier eligible* |
| Key pair | **Create new key pair** → nombre `infrabot`, tipo RSA, formato `.pem`. Se descarga solo: **guárdalo fuera del proyecto** (por ejemplo en `C:\Users\Usuario\.ssh\`) y no lo subas nunca |
| Network settings | VPC por defecto · Auto-assign public IP: **Enable** |
| Security group | Create security group `infrabot-sg` · solo **SSH, puerto 22, Source: My IP** · nada más |
| Storage | **30 GiB gp3**. La imagen de Ollama y el modelo ocupan ~5 GB |

Pulsa **Launch instance**. Cuando esté en **Running**, copia la **Public IPv4 address**.

## Paso 4. Conéctate por SSH

En PowerShell, en tu PC:

```powershell
cd C:\Users\Usuario\.ssh
# Solo la primera vez: deja el .pem legible solo para tu usuario (si no, SSH lo rechaza)
icacls .\infrabot.pem /inheritance:r
icacls .\infrabot.pem /grant:r "$($env:USERNAME):(R)"

ssh -i .\infrabot.pem ubuntu@<IP-PUBLICA>
```
La primera vez pregunta *Are you sure you want to continue connecting?*: escribe `yes`.

## Paso 5. Instala Docker (dentro de la EC2)

```bash
sudo apt-get update && sudo apt-get install -y ca-certificates curl git
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu
exit
```
Vuelve a entrar con el mismo comando `ssh` del paso 4 y comprueba:
```bash
docker --version && docker compose version
```

## Paso 6. Descarga el código (dentro de la EC2)

```bash
git clone https://github.com/<tu-usuario>/agente-infra.git
cd agente-infra
```
**Recomendado: deploy key de solo lectura** (sin tokens, y `git pull` funciona siempre):
```bash
ssh-keygen -t ed25519 -N '' -C infrabot-ec2-deploy -f ~/.ssh/github_deploy
printf 'Host github.com
  IdentityFile ~/.ssh/github_deploy
  IdentitiesOnly yes
' > ~/.ssh/config
cat ~/.ssh/github_deploy.pub     # cópiala en GitHub: repo → Settings → Deploy keys → Add (sin "Allow write access")
git clone git@github.com:<tu-usuario>/agente-infra.git
```

**Alternativa con token:** como el repositorio es privado, Git pide usuario y contraseña. La contraseña **no** es la de GitHub: es un token. Créalo en github.com → **Settings → Developer settings → Personal access tokens → Fine-grained tokens**, con acceso de solo lectura (*Contents: Read*) a este repositorio.

## Paso 7. Crea el .env (dentro de la EC2)

```bash
cp .env.example .env
nano .env
```
Pega los mismos valores de tu `.env` del PC: `LLM_API_KEY`, `LLM_MODEL` y `TELEGRAM_TOKEN`. Para guardar: `Ctrl+O`, `Enter`, `Ctrl+X`.

No hace falta tocar `EMBED_*`: el `docker-compose.yml` ya los fija para que apunten al contenedor de Ollama.

```bash
chmod 600 .env     # solo tu usuario puede leerlo
```

## Paso 8. Copia la base vectorial ya indexada (desde tu PC)

El corpus ya está indexado en tu PC con bge-m3 (5772 fragmentos). Se copia en vez de reindexar. Abre **otra** ventana de PowerShell en tu PC:

```powershell
cd C:\Users\Usuario\.ssh
scp -i .\infrabot.pem -r "C:\Users\Usuario\Downloads\agente-infra (1)\agente-infra\data\chroma" ubuntu@<IP-PUBLICA>:~/agente-infra/data/
scp -i .\infrabot.pem "C:\Users\Usuario\Downloads\agente-infra (1)\agente-infra\data\corpus\*.pdf" ubuntu@<IP-PUBLICA>:~/agente-infra/data/corpus/
```
Son ~100 MB entre los dos comandos. El segundo copia también los PDF externos, que no están en GitHub, para que el verificador los encuentre.

> **Importante:** la base se indexó con bge-m3. Si en la EC2 se usara otro modelo de embeddings, el bot respondería con fragmentos sin relación con la pregunta, **sin mostrar ningún error**.

## Paso 9. Levanta Ollama y descarga el modelo (dentro de la EC2)

```bash
cd ~/agente-infra
docker compose up -d ollama
docker compose exec ollama ollama pull bge-m3      # ~1,2 GB, una sola vez: queda en el volumen
```
Debe terminar con `success`.

## Paso 10. Levanta el bot

> **Antes, apaga el bot en tu PC.** Telegram solo admite un proceso leyendo el mismo token. Si hay dos, aparece `Conflict: terminated by other getUpdates request`.

```bash
docker compose up -d --build
docker compose exec agente python scripts/verificar_entorno.py
```
**Deberías ver:** OK en los 7 puntos y **Todo listo**. En el punto 3 debe aparecer `bge-m3 devuelve vectores de 1024 dimensiones`.

```bash
docker compose logs -f agente     # debe decir "InfraBot iniciado (long polling)". Sal con Ctrl+C
```
Escríbele a **@Agent_infrabot** en Telegram con el PC apagado o sin el bot local, y confirma que responde.

## Paso 11. Evidencias (entregable 12)

Toma capturas de:
1. La consola de EC2 con la instancia `infrabot` en estado **Running** y el tipo **t3.medium** visible.
2. La terminal SSH con:
   ```bash
   nproc && free -h && df -h / && uptime
   docker ps
   docker compose logs --tail 20 agente
   ```
3. El grupo de seguridad `infrabot-sg`, con solo el puerto 22 abierto.
4. Una conversación en Telegram mientras el bot corre en la EC2.

Opcional: medir la latencia **desde el VPS**:
```bash
docker compose exec agente python scripts/comparar.py
```

---

## Si algo falla

| Síntoma | Causa probable | Solución |
|---|---|---|
| `Permissions for 'infrabot.pem' are too open` | El `.pem` tiene permisos heredados de Windows | Repite los dos `icacls` del paso 4 |
| `Connection timed out` al hacer SSH | Tu IP cambió y el grupo de seguridad ya no la permite | EC2 → Security groups → `infrabot-sg` → Edit inbound rules → Source: **My IP** |
| `permission denied ... docker.sock` | No saliste y volviste a entrar después de `usermod` | `exit` y vuelve a entrar por SSH |
| Verificador punto 3: `Connection refused` | Ollama no está corriendo | `docker compose up -d ollama` |
| Verificador punto 3: `model "bge-m3" not found` | Falta descargar el modelo | Repite el paso 9 |
| Verificador punto 5: `0 fragmentos` | No se copió `data/chroma` | Repite el paso 8 |
| `Conflict: terminated by other getUpdates` | El bot también está corriendo en tu PC | Apágalo en el PC |
| El contenedor se reinicia solo (`docker ps` muestra *Restarting*) | Falta memoria o hay un error en el `.env` | `docker compose logs agente`. Revisa que la instancia sea t3.medium |

## Operación diaria

| Necesito… | Comando (en la EC2, carpeta `agente-infra`) |
|---|---|
| Ver si está vivo | `docker ps` |
| Ver los logs | `docker compose logs -f --tail 50 agente` |
| Reiniciar | `docker compose restart` |
| Actualizar el código | `git pull && docker compose up -d --build` |
| Ver las trazas de hoy | `tail -n 5 traces/$(date +%F).jsonl` |
| Apagar todo | `docker compose down` |

## Costos

- Una **t3.medium** en us-east-1 cuesta ~USD 0,04 por hora (~USD 1 por día), más ~USD 0,005 por hora de la IP pública y el disco de 30 GiB. Se descuenta de tus créditos de AWS.
- c7i-flex.large y m7i-flex.large cuestan ~USD 0,09 por hora (~USD 2 por día). Con el plan gratuito se descuentan de los créditos, sin cargo a la tarjeta.
- Si no la vas a usar durante varios días antes de la sustentación, puedes hacer **Stop** y luego **Start**. Ten en cuenta que **la IP pública cambia** al volver a encenderla; el bot sigue funcionando igual porque no depende de la IP.
- Después de la sustentación: EC2 → Instance state → **Terminate**. *Stop* sigue cobrando el disco.
