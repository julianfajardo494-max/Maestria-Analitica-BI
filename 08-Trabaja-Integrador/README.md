# 🧠 Trabajo Integrador (Tesis M.Sc.): Clasificación Binaria con CNN y ML Clásico sobre Tractografía DTI

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.21%20%7C%20Keras%203.13-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-3.4.1-189FDD?style=for-the-badge)](https://xgboost.readthedocs.io/)
[![CRISP-DM](https://img.shields.io/badge/Metodología-CRISP--DM%20%2B%20TRIPOD%2BAI-8C1D24?style=for-the-badge)](https://www.tripod-statement.org/)
[![Status](https://img.shields.io/badge/Estado-Completado%20(M.Sc.%20Univalle)-10B981?style=for-the-badge)]()

> **Maestría en Analítica e Inteligencia de Negocios — Universidad del Valle (Cali, Colombia)**  
> **Autores:** Julián Andrés Fajardo Salcedo · Nicolás Esteban Galeano Sánchez  
> **Dirección:** Deisy Chaves Sánchez · Oswaldo Solarte Pabón (EISC) · Marcela Agudelo Ríos · Daniela Salcedo Posso (Facultad de Salud)  
> **Alcance:** Investigación exploratoria y metodológica (no diagnóstico clínico).

---

## 📌 Documentación Ejecutiva — Metodología STAR

### 1️⃣ Situación (Contexto Clínico y Analítico)
Las enfermedades neurológicas crónicas constituyen una prioridad global de salud pública y se asocian con alteraciones microestructurales de la sustancia blanca que la resonancia magnética estructural convencional no cuantifica de forma objetiva. Aunque la **tractografía por Imágenes de Tensor de Difusión (DTI)** permite caracterizar cuatro fascículos témporo-límbicos bilaterales clave —**arcuato (`arc`)**, **uncinado (`unc`)**, **longitudinal medio (`MdLF`)** y **longitudinal inferior (`ILF`)**—, su evaluación clínica depende en gran medida de la inspección visual experta, lo que introduce variabilidad interobservador.

El reto técnico consistió en trabajar con una **cohorte clínica real, pequeña y desbalanceada** ($N = 76$ sujetos: $58$ pacientes con lesión neurológica [`E#`, $76.3\%$] y $18$ controles sanos [`S#`, $23.7\%$]), procesada en **espacio nativo de vóxel ($1\text{ mm}$ isotrópico)** a partir de contenedores binarios y tabulares de **DSI Studio** (`.tt.gz`, `.fz` y `*_tract_stat*.txt`), donde el riesgo de sobreajuste, fuga de datos (*data leakage*) y confusores de adquisición es crítico.

---

### 2️⃣ Tarea (Objetivo y Criterios de Éxito)
Diseñar, auditar y evaluar bajo **CRISP-DM** y los lineamientos **TRIPOD+AI** un **marco comparativo dual reproducible** para responder si las **Redes Neuronales Convolucionales (CNN)** con transferencia de aprendizaje sobre proyecciones bidimensionales de tractografía (`FA + DEC`) capturan información morfológica discriminativa más allá del contraste global de intensidad y de una línea base tabular clásica interpretable.

**Criterios fijados *a priori*:**
* **Unidad estricta de partición:** el sujeto (nunca la imagen ni el tracto), eliminando fuga de información entre cortes y vistas.
* **Criterio operativo principal:** **Exactitud Balanceada (`BA`)** en umbral fijo $\tau = 0.5$ (penaliza el colapso hacia la clase mayoritaria).
* **Inferencia libre de umbral:** **`AUC-ROC`** con intervalos de confianza al $95\%$ ($\text{IC}_{95\%}$) por *bootstrap* estratificado de sujetos ($2\,000$ remuestras), pruebas de permutación ($1\,000$ iteraciones) y contrastes pareados $\Delta\text{AUC}$ con ajuste de Holm–Bonferroni.
* **Comparadores obligatorios contra confusores:** control técnico de conteo/volumen/superficie ($24$ vars.), referencia no anatómica de intensidad global ($24$ estadísticos) y línea base geométrica/PCA ($80$ descriptores).

---

### 3️⃣ Acción (Arquitectura, Ingeniería de Datos y Modelado)

Se implementó un ecosistema modular determinista (`SEMILLA = 42`) articulado en cuatro módulos de cuadernos:

```text
08-Trabaja-Integrador/
├── 📄 README.md                                  # Documentación STAR del Trabajo Integrador
├── 📄 .gitignore                                 # Bloqueo estricto de neuroimágenes y datos clínicos (Ley 1581)
├── 📓 notebooks/Archivo1_Pipeline_Tabular_Clasificacion.ipynb    # Archivo 1: ETL, ANCOVA HC3, ML Clásico, Ablación y CV Anidada (N=76)
├── 📓 notebooks/Archivo2_Vision_Computador_Clustering_Tractos.ipynb           # Archivo 2 (piloto): Decodificación TinyTrack, coalineación 48 ejes, Húngaro
├── 📓 notebooks/Archivo2_Preprocesamiento_masivo.ipynb  # Archivo 2 (masivo): Motor QC (19 reglas V01–V19) y render 2D FA+DEC
└── 📓 notebooks/Archivo3B_Transferencia.ipynb   # Archivo 3B: Referencia intensidad, Estrategias A/B/B2 y cruce vs. Archivo 1