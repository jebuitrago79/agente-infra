# Recall@k del RAG

Preguntas RAG: 20 (`data/eval/evaluacion.csv`). Acierto: algún fragmento coincide en documento y página.
k del agente: **4**. Embeddings: `bge-m3`. Fragmentos: 900 caracteres, solape 150.

| Modo | k=1 | k=4 | k=8 |
|---|---|---|---|
| cuota | 16/20 (80%) | 17/20 (85%) | 19/20 (95%) |
| global | 13/20 (65%) | 15/20 (75%) | 16/20 (80%) |

## Detalle con k=4

| Modo | ID | Acierto | Posición | Esperado | Primer recuperado | Similitud |
|---|---|---|---|---|---|---|
| cuota | E01 | sí | 1 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.6 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.6 | 0.6203 |
| cuota | E02 | sí | 1 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.8 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.8 | 0.7412 |
| cuota | E03 | sí | 3 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.14 | cisco-campus-lan-wlan-design-guide.pdf p.25 | 0.6079 |
| cuota | E04 | no |  | curso-u1-fundamentos-sistemas-distribuidos.pdf p.18 | curso-lab-3tier-despliegue-manual-aws.pdf p.3 | 0.5688 |
| cuota | E05 | sí | 1 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.9 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.9 | 0.5836 |
| cuota | E06 | no |  | curso-taller-cap-pacelc-arquitecturas.pdf p.1 | curso-taller-cap-pacelc-arquitecturas.pdf p.4 | 0.6155 |
| cuota | E07 | sí | 1 | curso-taller-cap-pacelc-arquitecturas.pdf p.1 | curso-taller-cap-pacelc-arquitecturas.pdf p.1 | 0.645 |
| cuota | E08 | sí | 1 | curso-taller-cap-pacelc-arquitecturas.pdf p.2 | curso-taller-cap-pacelc-arquitecturas.pdf p.2 | 0.5617 |
| cuota | E09 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.8 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.8 | 0.6885 |
| cuota | E10 | sí | 2 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.9 | nist-sp800-34r1-contingencia.pdf p.70 | 0.6325 |
| cuota | E11 | sí | 3 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.10 | aws-wa-reliability-pillar.pdf p.19 | 0.6972 |
| cuota | E12 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.12 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.12 | 0.6885 |
| cuota | E13 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.13 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.13 | 0.626 |
| cuota | E14 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.16 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.16 | 0.5997 |
| cuota | E15 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.21 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.21 | 0.6666 |
| cuota | E16 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.23 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.23 | 0.6119 |
| cuota | E17 | sí | 2 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.27 | aws-wa-cost-optimization-pillar.pdf p.104 | 0.6462 |
| cuota | E18 | sí | 1 | curso-taller-seguridad-infraestructura.pdf p.8 | curso-taller-seguridad-infraestructura.pdf p.8 | 0.6888 |
| cuota | E19 | no |  | curso-lab-3tier-iac-terraform-aws.pdf p.4 | curso-lab-3tier-iac-terraform-aws.pdf p.10 | 0.5496 |
| cuota | E20 | sí | 1 | nist-sp800-145-cloud.pdf p.6 | nist-sp800-145-cloud.pdf p.6 | 0.7044 |
| global | E01 | sí | 1 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.6 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.6 | 0.6203 |
| global | E02 | sí | 1 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.8 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.8 | 0.7412 |
| global | E03 | no |  | curso-u1-fundamentos-sistemas-distribuidos.pdf p.14 | cisco-campus-lan-wlan-design-guide.pdf p.25 | 0.6079 |
| global | E04 | no |  | curso-u1-fundamentos-sistemas-distribuidos.pdf p.18 | curso-lab-3tier-despliegue-manual-aws.pdf p.3 | 0.5688 |
| global | E05 | sí | 1 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.9 | curso-u1-fundamentos-sistemas-distribuidos.pdf p.9 | 0.5836 |
| global | E06 | no |  | curso-taller-cap-pacelc-arquitecturas.pdf p.1 | curso-taller-cap-pacelc-arquitecturas.pdf p.4 | 0.6155 |
| global | E07 | sí | 1 | curso-taller-cap-pacelc-arquitecturas.pdf p.1 | curso-taller-cap-pacelc-arquitecturas.pdf p.1 | 0.645 |
| global | E08 | sí | 1 | curso-taller-cap-pacelc-arquitecturas.pdf p.2 | curso-taller-cap-pacelc-arquitecturas.pdf p.2 | 0.5617 |
| global | E09 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.8 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.8 | 0.6885 |
| global | E10 | sí | 2 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.9 | nist-sp800-34r1-contingencia.pdf p.70 | 0.6325 |
| global | E11 | no |  | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.10 | aws-wa-reliability-pillar.pdf p.19 | 0.6972 |
| global | E12 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.12 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.12 | 0.6885 |
| global | E13 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.13 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.13 | 0.626 |
| global | E14 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.16 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.16 | 0.5997 |
| global | E15 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.21 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.21 | 0.6666 |
| global | E16 | sí | 1 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.23 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.23 | 0.6119 |
| global | E17 | sí | 2 | curso-disponibilidad-balanceo-observabilidad-finops.pdf p.27 | aws-wa-cost-optimization-pillar.pdf p.104 | 0.6462 |
| global | E18 | sí | 1 | curso-taller-seguridad-infraestructura.pdf p.8 | curso-taller-seguridad-infraestructura.pdf p.8 | 0.6888 |
| global | E19 | no |  | curso-lab-3tier-iac-terraform-aws.pdf p.4 | curso-lab-3tier-iac-terraform-aws.pdf p.10 | 0.5496 |
| global | E20 | sí | 1 | nist-sp800-145-cloud.pdf p.6 | nist-sp800-145-cloud.pdf p.6 | 0.7044 |
