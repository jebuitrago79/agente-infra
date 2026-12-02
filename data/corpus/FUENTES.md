# Fuentes del corpus (RAG)

Materia: Infraestructura de TI / Sistemas Distribuidos (CT07052, 2026-2).
Todos los archivos están en `data/corpus/`. Son PDF con texto seleccionable, sin escaneos.
Las URLs se comprobaron el 2026-11-29. Los documentos en inglés se dejan así: los embeddings son multilingües y el bot responde en español.

- **Diapositivas del curso (`curso-*.pdf`)**: ya están en `data/corpus/`.
- **Externos**: se descargan con `python scripts/preparar_corpus.py`. Ese mismo script verifica que todos los PDF tengan texto (al menos 200 caracteres por página).

## 1. Temas de la materia

| # | Tema | Subtemas que cubre |
|---|------|--------------------|
| 1 | Fundamentos de sistemas distribuidos | Definición, fallos parciales, paso de mensajes, relojes lógicos, transparencias, falacias, consenso |
| 2 | Teorema CAP, PACELC y modelos arquitectónicos | Consistencia vs. disponibilidad vs. latencia; centralizada, descentralizada, P2P, híbrida |
| 3 | Redes | TCP/IP, puertos, VPC y subredes, proxy inverso, diseño de red con alta disponibilidad |
| 4 | Cloud computing | Características, modelos IaaS/PaaS/SaaS, modelos de despliegue, EC2, regiones y AZ |
| 5 | Virtualización y contenedores | Hipervisores, máquinas virtuales, Docker y su seguridad |
| 6 | Disponibilidad, escalabilidad y balanceo de carga | SLA, nueves, SLA compuesto, MTTF/MTTR, scale-up/out, elasticidad, Multi-AZ |
| 7 | Observabilidad | Métricas, logs, trazas distribuidas, alertas, SLI/SLO |
| 8 | FinOps | Modelos de compra (On-Demand, Reserved, Savings Plans, Spot), optimización de costos |
| 9 | Seguridad en infraestructura | Responsabilidad compartida, IAM, autenticación y autorización, MFA, Zero Trust, cifrado en tránsito y en reposo |
| 10 | Continuidad y recuperación ante desastres | BIA, planes de contingencia, RTO/RPO, backups |
| 11 | Infraestructura como código | Terraform, despliegue manual vs. automatizado, DevOps |
| 12 | Documentación de arquitectura | Diagramas, runbooks, registros de decisiones (ADR) |

## 2. Documentos por tema

| Tema | Archivo | Documento | Autor / organismo | Año | Idioma | URL oficial |
|------|---------|-----------|-------------------|-----|--------|-------------|
| 1 | `curso-u1-fundamentos-sistemas-distribuidos.pdf` | Fundamentos de los sistemas distribuidos (Módulo 1) | Ing. Solangie Garavito, curso | 2026 | ES | Material del curso |
| 1 | `raft-consensus-ongaro-ousterhout.pdf` | In Search of an Understandable Consensus Algorithm (Extended Version) | D. Ongaro, J. Ousterhout, Stanford (USENIX ATC '14) | 2014 | EN | https://raft.github.io/raft.pdf |
| 2 | `curso-taller-cap-pacelc-arquitecturas.pdf` | Taller: Teorema CAP, modelo PACELC y arquitecturas | Ing. Solangie Garavito, curso | 2026 | ES | Material del curso |
| 2 | `abadi-pacelc-consistency-tradeoffs.pdf` | Consistency Tradeoffs in Modern Distributed Database System Design | D. J. Abadi, IEEE *Computer* | 2012 | EN | https://www.cs.umd.edu/~abadi/papers/abadi-pacelc.pdf |
| 3 | `rfc9293-tcp.pdf` | RFC 9293: Transmission Control Protocol (TCP) | IETF | 2022 | EN | https://www.rfc-editor.org/rfc/rfc9293.pdf |
| 3 | `cisco-campus-lan-wlan-design-guide.pdf` | Campus LAN and Wireless LAN Solution Design Guide (Cisco Validated Design) | Cisco | 2020 | EN | https://www.cisco.com/c/en/us/td/docs/solutions/CVD/Campus/cisco-campus-lan-wlan-design-guide.pdf |
| 4 | `nist-sp800-145-cloud.pdf` | The NIST Definition of Cloud Computing (SP 800-145) | P. Mell, T. Grance, NIST | 2011 | EN | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-145.pdf |
| 4 | `curso-lab1-aws-ec2-maquinas-virtuales.pdf` | Guía AWS: Creación de máquinas virtuales (EC2) | Curso | 2026 | ES | Material del curso |
| 5 | `nist-sp800-125-virtualizacion.pdf` | Guide to Security for Full Virtualization Technologies (SP 800-125) | NIST | 2011 | EN | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-125.pdf |
| 5 | `nist-sp800-190-contenedores.pdf` | Application Container Security Guide (SP 800-190) | NIST | 2017 | EN | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-190.pdf |
| 6 | `curso-disponibilidad-balanceo-observabilidad-finops.pdf` | Disponibilidad, balanceo de carga, observabilidad y FinOps | Curso | 2026 | ES | Material del curso |
| 6 | `aws-wa-reliability-pillar.pdf` | Reliability Pillar, AWS Well-Architected Framework | Amazon Web Services | 2024 | EN | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/reliability-pillar/wellarchitected-reliability-pillar.pdf |
| 6 | `aws-fault-isolation-boundaries.pdf` | AWS Fault Isolation Boundaries (regiones, AZ, plano de control y de datos) | Amazon Web Services | 2026 | EN | https://docs.aws.amazon.com/pdfs/whitepapers/latest/aws-fault-isolation-boundaries/aws-fault-isolation-boundaries.pdf |
| 7 | `aws-wa-operational-excellence-pillar.pdf` | Operational Excellence Pillar, AWS Well-Architected Framework | Amazon Web Services | 2024 | EN | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/operational-excellence-pillar/wellarchitected-operational-excellence-pillar.pdf |
| 7 | `google-dapper-tracing.pdf` | Dapper, a Large-Scale Distributed Systems Tracing Infrastructure | B. Sigelman et al., Google | 2010 | EN | https://static.googleusercontent.com/media/research.google.com/en//archive/papers/dapper-2010-1.pdf |
| 8 | `aws-wa-cost-optimization-pillar.pdf` | Cost Optimization Pillar, AWS Well-Architected Framework | Amazon Web Services | 2024 | EN | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/cost-optimization-pillar/wellarchitected-cost-optimization-pillar.pdf |
| 9 | `curso-seguridad-infraestructura-ti-ocr.pdf` | Seguridad en infraestructura de TI (caso BancaMiaColombia) | Curso | 2026 | ES | Material del curso (ver nota 1) |
| 9 | `curso-taller-seguridad-infraestructura.pdf` | Taller de seguridad en infraestructura (caso UniBarbosaCatólica) | Ing. Solangie Garavito, curso | 2026 | ES | Material del curso |
| 9 | `nist-sp800-207-zero-trust.pdf` | Zero Trust Architecture (SP 800-207) | S. Rose et al., NIST | 2020 | EN | https://nvlpubs.nist.gov/nistpubs/SpecialPublications/NIST.SP.800-207.pdf |
| 9 | `aws-wa-security-pillar.pdf` | Security Pillar, AWS Well-Architected Framework (incluye responsabilidad compartida e IAM) | Amazon Web Services | 2024 | EN | https://docs.aws.amazon.com/pdfs/wellarchitected/latest/security-pillar/wellarchitected-security-pillar.pdf |
| 10 | `nist-sp800-34r1-contingencia.pdf` | Contingency Planning Guide for Federal Information Systems (SP 800-34 Rev. 1) | NIST | 2010 | EN | https://nvlpubs.nist.gov/nistpubs/Legacy/SP/nistspecialpublication800-34r1.pdf |
| 11 | `curso-lab-3tier-despliegue-manual-aws.pdf` | Laboratorio: sistema 3-tier distribuido en AWS, despliegue manual | Curso | 2026 | ES | Material del curso |
| 11 | `curso-lab-3tier-iac-terraform-aws.pdf` | Laboratorio: sistema 3-tier en AWS con Terraform | Curso | 2026 | ES | Material del curso |
| 11 | `aws-introduction-devops-iac.pdf` | Introduction to DevOps on AWS (sección de Infrastructure as Code) | Amazon Web Services | 2023 | EN | https://docs.aws.amazon.com/pdfs/whitepapers/latest/introduction-devops-aws/introduction-devops-aws.pdf |
| 12 | `curso-u4-documentacion-infraestructura.pdf` | Documentación de arquitectura de infraestructura (Unidad 04) | Curso | 2026 | ES | Material del curso |
| 12 | `aws-adr-architectural-decision-records.pdf` | Using architectural decision records to streamline decision-making | AWS Prescriptive Guidance | 2022 | EN | https://docs.aws.amazon.com/pdfs/prescriptive-guidance/latest/architectural-decision-records/architectural-decision-records.pdf |

## 3. Notas

1. **`curso-seguridad-infraestructura-ti-ocr.pdf`**: la presentación original estaba hecha de imágenes (1.8 mil caracteres en 21 páginas). Se le pasó OCR (Tesseract, español + inglés) y ahora tiene unos 9.5 mil caracteres. Los títulos y viñetas salen bien, pero el texto de los diagramas trae ruido. Si hay una versión con texto real (el .pptx o un PDF exportado de Google Slides), conviene reemplazarla.
2. **Descartados por la regla de "no escaneado"**:
   - Lamport, *Time, Clocks, and the Ordering of Events* (1978): la copia oficial es un escaneo con OCR y tiene errores.
   - Gilbert y Lynch, prueba del teorema CAP (copia de CMU): extrae texto ilegible por la codificación de fuentes.
3. **Azure**: Microsoft Learn (Well-Architected y Cloud Adoption Framework) solo publica páginas HTML, no un PDF estable. Por eso no se incluye. Las equivalencias Azure ↔ AWS ya están en `curso-lab1-aws-ec2-maquinas-virtuales.pdf`.
4. **Tamaño**: los pilares de AWS Well-Architected son largos (entre 300 y 550 mil caracteres cada uno). Si el índice crece mucho o el retrieval se llena de AWS, se pueden quitar de `FUENTES` en el script.
5. **No incluido**: `Parcial_Corte2.docx` no se metió al corpus, porque es una evaluación y no un material de consulta.
6. **Referencia ampliada**: la hoja *Biblioteca de Infraestructura de TI y Sistemas Distribuidos* (68 títulos) tiene más fuentes. La mayoría son libros de pago (O'Reilly, Pearson) o normas ISO, que no se pueden redistribuir y por eso no entran al corpus.
