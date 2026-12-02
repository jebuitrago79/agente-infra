# Despliegue en AWS EC2

Objetivo: el bot corre 24/7 en una EC2, con Docker Compose, y sigue funcionando el día de la sustentación.

## Arquitectura del despliegue

```
 Tu PC ──SSH (puerto 22, solo tu IP)──► EC2 t3.small (Ubuntu)
                                         └─ Docker Compose
                                              └─ contenedor "infrabot"
                                                   ├─ bot (long polling) ──HTTPS saliente──► api.telegram.org
                                                   ├─ agente ──HTTPS saliente──► Gemini API
                                                   └─ Chroma (en disco: ./data/chroma)
```

- **Sin puertos de entrada para el bot:** con long polling, el bot es el que llama a Telegram, así que el grupo de seguridad solo abre el puerto 22 (SSH) para tu IP.
- **Volúmenes:** el corpus, la base vectorial y las trazas viven en carpetas de la EC2 (`./data`, `./traces`). Si el contenedor se reconstruye, no se pierden.
- **`restart: unless-stopped`:** si la EC2 se reinicia o el bot falla, Docker lo vuelve a levantar.

## Paso 1. Protege la cuenta
1. Entra a Billing → Budgets y crea un presupuesto mensual con alerta por correo (por ejemplo, USD 10).
2. Trabaja en la región **us-east-1 (N. Virginia)**, igual que en los laboratorios del curso.

## Paso 2. Lanza la EC2
EC2 → Instances → Launch instances:

| Campo | Valor |
|---|---|
| Name | `infrabot` |
| AMI | Ubuntu Server 24.04 LTS |
| Instance type | **t3.small** (2 vCPU, 2 GB). La t3.micro (1 GB) se queda corta al construir la imagen |
| Key pair | Crea `infrabot` (.pem) y guárdalo bien. **No lo subas al repositorio** |
| Network | VPC por defecto, Auto-assign public IP: **Enable** |
| Security group | Nuevo `sg-infrabot`: solo **SSH 22 desde My IP**. Nada más |
| Storage | 20 GiB gp3 |

## Paso 3. Conéctate por SSH
En PowerShell, desde la carpeta donde está el `.pem`:

```powershell
# Solo la primera vez en Windows: deja el .pem legible solo para tu usuario
icacls .\infrabot.pem /inheritance:r
icacls .\infrabot.pem /grant:r "$($env:USERNAME):(R)"

ssh -i .\infrabot.pem ubuntu@<IP-PUBLICA-EC2>
```

## Paso 4. Instala Docker (dentro de la EC2)
```bash
sudo apt-get update && sudo apt-get install -y ca-certificates curl git
curl -fsSL https://get.docker.com | sudo sh
sudo usermod -aG docker ubuntu
exit        # sal y vuelve a entrar por SSH para que el grupo docker aplique
```
Al volver a entrar, comprueba con `docker --version` y `docker compose version`.

## Paso 5. Lleva el código
**Opción A (recomendada): GitHub.** Ya lo necesitas para el entregable 1.
```bash
git clone https://github.com/<tu-usuario>/agente-infra.git
cd agente-infra
```
Si el repositorio es privado, crea un token en GitHub (Settings → Developer settings → Personal access tokens) y úsalo como contraseña.

**Opción B: copiar desde tu PC** (en PowerShell, en tu PC):
```powershell
scp -i .\infrabot.pem -r .\agente-infra ubuntu@<IP-PUBLICA-EC2>:~/
```

## Paso 6. Crea el .env en la EC2
```bash
cp .env.example .env
nano .env          # pega LLM_API_KEY, LLM_MODEL y TELEGRAM_TOKEN. Guarda: Ctrl+O, Enter, Ctrl+X
chmod 600 .env     # solo tu usuario puede leerlo
```

## Paso 7. Corpus y base vectorial
**Recomendado:** copia la carpeta `data` que ya indexaste en tu PC. Así no gastas otra vez la cuota de embeddings de Gemini. En PowerShell, en tu PC:
```powershell
scp -i .\infrabot.pem -r .\agente-infra\data ubuntu@<IP-PUBLICA-EC2>:~/agente-infra/
```
**Alternativa:** descarga e indexa dentro de la EC2:
```bash
docker compose build
docker compose run --rm agente python scripts/preparar_corpus.py
docker compose run --rm agente python -m app.rag.ingest
```

## Paso 8. Levanta el bot
> **Importante:** apaga primero el bot en tu PC. Telegram solo admite un proceso leyendo el mismo token. Si hay dos, aparece el error `Conflict: terminated by other getUpdates request`.

```bash
docker compose up -d --build
docker compose logs -f          # debe decir "InfraBot iniciado (long polling)". Sal con Ctrl+C
docker compose exec agente python scripts/verificar_entorno.py
```
Escríbele al bot desde Telegram y confirma que responde.

## Paso 9. Evidencias (entregable 12)
Toma capturas de:
1. La consola de EC2 con la instancia `infrabot` en estado **Running** (con el tipo t3.small visible).
2. La terminal SSH con estos comandos:
   ```bash
   nproc && free -h && df -h / && uptime
   docker ps
   docker compose logs --tail 20
   ```
3. El grupo de seguridad, con solo el puerto 22 abierto.
4. Una conversación en Telegram mientras el bot corre en la EC2.

Para medir la latencia **desde el VPS** (opcional en la Ruta 2):
```bash
docker compose exec agente python scripts/comparar.py
```

## Operación diaria
| Necesito… | Comando (en la EC2, carpeta `agente-infra`) |
|---|---|
| Ver si está vivo | `docker ps` |
| Ver los logs | `docker compose logs -f --tail 50` |
| Reiniciar | `docker compose restart` |
| Actualizar el código | `git pull && docker compose up -d --build` |
| Ver las trazas de hoy | `tail -n 5 traces/$(date +%F).jsonl` |
| Apagar el bot | `docker compose down` |

## Costos
- La EC2 y su IP pública se cobran por hora mientras la instancia está encendida, y se descuentan de tus créditos de AWS. Déjala encendida hasta la sustentación.
- Después de la sustentación: EC2 → Instance state → **Terminate** (no Stop: Stop sigue cobrando el disco EBS).
