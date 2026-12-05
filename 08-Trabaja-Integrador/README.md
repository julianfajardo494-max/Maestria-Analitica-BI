# 🧠 Trabajo Integrador (Tesis M.Sc.): Clasificación Binaria con CNN y ML Clásico sobre Tractografía DTI

[![Python](https://img.shields.io/badge/Python-3.13-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://www.python.org/)
[![TensorFlow](https://img.shields.io/badge/TensorFlow-2.21%20%7C%20Keras%203.13-FF6F00?style=for-the-badge&logo=tensorflow&logoColor=white)](https://www.tensorflow.org/)
[![Scikit-Learn](https://img.shields.io/badge/scikit--learn-1.6.1-F7931E?style=for-the-badge&logo=scikitlearn&logoColor=white)](https://scikit-learn.org/)
[![XGBoost](https://img.shields.io/badge/XGBoost-3.4.1-189FDD?style=for-the-badge)](https://xgboost.readthedocs.io/)
[![CRISP-DM](https://img.shields.io/badge/Metodología-CRISP--DM%20%2B%20TRIPOD%2BAI-8C1D24?style=for-the-badge)](https://www.tripod-statement.org/)
[![Status](https://img.shields.io/badge/Estado-Completado%20(M.Sc.%20Univalle)-10B981?style=for-the-badge)]()

> **Maestría en Analítica e Inteligencia de Negocios — Universidad del Valle (Cali, Colombia)**  
> **Autores:** Julián Andrés Fajardo Salcedo · Nicolás Esteban Galeano Sánchez  
> **Dirección:** Deisy Chaves Sánchez · Oswaldo Solarte Pabón *(EISC)* · Marcela Agudelo Ríos · Daniela Salcedo Posso · Carlos Arturo González Acosta *(Facultad de Salud / CEC)*  
> **Alcance:** Investigación exploratoria y metodológica (no diagnóstico clínico).

---

## 📌 Documentación Ejecutiva — Metodología STAR

### 1️⃣ Situación (Contexto Clínico y Analítico)

Las enfermedades neurológicas crónicas constituyen una prioridad global de salud pública y se asocian con alteraciones microestructurales de la sustancia blanca que la resonancia magnética estructural convencional no cuantifica de forma objetiva. Aunque la **tractografía por Imágenes de Tensor de Difusión (DTI)** permite caracterizar cuatro fascículos témporo-límbicos bilaterales clave —**arcuato (`arc`)**, **uncinado (`unc`)**, **longitudinal medio (`MdLF`)** y **longitudinal inferior (`ILF`)**—, su evaluación clínica depende en gran medida de la inspección visual experta, lo que introduce variabilidad interobservador.

El reto técnico consistió en trabajar con una **cohorte clínica real, pequeña y desbalanceada** ($N = 76$ sujetos: $58$ pacientes con lesión neurológica [`E#`, $76.3\,\%$] y $18$ controles sanos [`S#`, $23.7\,\%$]), procesada en **espacio nativo de vóxel ($1\text{ mm}$ isotrópico)** a partir de contenedores binarios y tabulares de **DSI Studio** (`.tt.gz`, `.fz` y `*_tract_stat*.txt`), donde el riesgo de sobreajuste, fuga de datos (*data leakage*) y confusores de adquisición es crítico.

---

### 2️⃣ Tarea (Objetivo y Criterios de Éxito)

Diseñar, auditar y evaluar bajo **CRISP-DM** y los lineamientos **TRIPOD+AI** un **marco comparativo dual reproducible** para responder si las **Redes Neuronales Convolucionales (CNN)** con transferencia de aprendizaje sobre proyecciones bidimensionales de tractografía (`FA + DEC`) capturan información morfológica discriminativa más allá del contraste global de intensidad y de una línea base tabular clásica interpretable.

**Criterios fijados *a priori*:**
* **Unidad estricta de partición:** el sujeto (`subject_id`), prohibiendo que cortes de un mismo individuo aparezcan en entrenamiento y prueba.
* **Criterio operativo principal:** **Exactitud Balanceada (`BA`)** en umbral fijo $\tau = 0.5$ (penaliza el colapso hacia la clase mayoritaria).
* **Inferencia libre de umbral:** **`AUC-ROC`** con intervalos de confianza al $95\,\%$ ($\text{IC}_{95\,\%}$) por *bootstrap* estratificado de sujetos ($2\,000$ remuestras), pruebas de permutación ($1\,000$ iteraciones) y contrastes pareados $\Delta\text{AUC}$ con ajuste de Holm–Bonferroni.
* **Comparadores obligatorios contra confusores:** control técnico de conteo/volumen/superficie ($24$ vars.), referencia no anatómica de intensidad global ($24$ estadísticos) y línea base geométrica/PCA ($80$ descriptores).

---

### 3️⃣ Acción (Arquitectura, Ingeniería de Datos y Modelado)

Se implementó un ecosistema modular determinista (`SEMILLA = 42`) articulado en cuatro cuadernos reproducibles dentro de `notebooks/`:

* `README.md` — Documentación ejecutiva STAR del Trabajo Integrador.
* `.gitignore` — Bloqueo estricto de neuroimágenes, modelos y datos clínicos (Ley 1581 de 2012).
* `notebooks/Archivo1_Pipeline_Tabular_Clasificacion.ipynb` — **Archivo 1:** ETL, ANCOVA HC3, ML Clásico, Ablación, Reserva Ciega ($n=12$) y CV Anidada ($N=76$).
* `notebooks/Archivo2_Vision_Computador_Clustering_Tractos.ipynb` — **Archivo 2 (Piloto `S1`):** Decodificación *TinyTrack*, coalineación en $48$ orientaciones, algoritmo húngaro y biometría 3D/2D.
* `notebooks/Archivo2_Preprocesamiento_masivo.ipynb` — **Archivo 2 (Masivo):** Motor de control de calidad (`V01–V19`), auditoría de etiquetas (`V06`) y generación de proyecciones 2D `FA + DEC`.
* `notebooks/Archivo3B_Transferencia.ipynb` — **Archivo 3B:** Referencia de intensidad global, Estrategias CNN (`A`, `B`, `B2`), sensibilidad en malla común ($n=61$) y cruce pareado frente al Archivo 1.

#### 🔧 Ingeniería de Datos y Prevención de Fugas (ETL & QC)
1. **Decodificación nativa en RAM (Python):** Descompresión directa en memoria (`gzip`, `io.BytesIO`, `scipy.io.loadmat`) de binarios `.tt.gz` (formato *TinyTrack*, decodificación vectorial $O(P)$) y reconstrucción del volumen 3D de FA (`.fz`) validando coalineación en **48 orientaciones de ejes**.
2. **Marco de auditoría de 19 reglas (`V01–V19`):** Reauditoría determinista de etiquetas anatómicas por conteo exacto de *streamlines* contra el reporte del especialista (`V06`: $76/76$ `COINCIDE`), verificación de lateralidad hemisférica ($528/528$ pares consistentes, prohibiendo *horizontal flip* en aumento de datos) y delimitación de cohorte principal ($n = 66$: $8$ tractos completos y $\ge 500$ *streamlines*; $1\,584$ imágenes `FA + DEC` centradas en lienzo $221 \rightarrow 224 \times 224 \times 3$).
3. **Encapsulamiento intra-pliegue:** Imputación por mediana, escalado (`StandardScaler`), ponderación de clases, `SMOTE`, submuestreo 1:1 y parada temprana interna encapsulados dentro de `StratifiedGroupKFold` por sujeto.
4. **Trazabilidad criptográfica:** Huellas `SHA-256` sobre insumos y $35$ artefactos (`manifiesto_sha256.csv`, `manifiesto_sha256_3b.csv`) y firma de tensores (`HASH_X = 87944f917e`).

#### 🤖 Escalera Comparativa de Modelos
* **Rama Tabular Clásica (`Archivo 1`, $N = 76$, $72$ variables congeladas):** Regresión Logística $L_2$ (modelo primario *a priori*), KNN, Random Forest, XGBoost y Árbol de Decisión, evaluados en CV $5 \times 5$, ablación por bloques (`Principal`, `Solo difusión`, `Solo forma`, `Control técnico`), reserva ciega interna ($n = 12$) y **Validación Cruzada Anidada ($3 \times 5 \times 15$ configuraciones)**.
* **Rama Visión Profunda (`Archivo 3B`, $n = 66$, $1\,584$ imágenes):** `DenseNet121`, `ResNet50V2` y `VGG16` (pesos *ImageNet*) bajo:
  * **Estrategia A (*a priori*):** Base convolucional congelada + `GAP` + Regresión Logística $L_2$ ($C = 0.01$, $5$ repeticiones).
  * **Estrategia B (*a priori*):** Afinado progresivo en 2 fases con Adam, *BatchNorm* congelada y aumento sin volteo ($1$ repetición).
  * **Estrategia B2 (*post hoc* exploratoria):** Afinado con SGD + Nesterov, mayor paciencia y descongelamiento profundo ($1$ repetición).
* **Controles obligatorios:** Referencia no anatómica de $24$ estadísticos de brillo, sensibilidad en malla común ($n = 61$) y línea base geométrica/PCA de $80$ descriptores.

---

### 4️⃣ Resultados (Evidencia Cuantitativa e Impacto Metodológico)

#### 🔬 Hallazgo Microestructural (Controlado por Confusores)
* Los pacientes presentaron un patrón **bilateral y difuso** de menor `FA` y mayor `RD` y `MD` en los ocho tractos (**$16/16$ contrastes de FA y RD significativos**, $q(\text{BH}) < 0.05$).
* El ajuste **ANCOVA con errores robustos HC3** por $\log_{10}(\text{streamlines})$ mantuvo el signo y la significación en $16/16$ contrastes (variación mediana de $\beta = -0.2\,\%$), descartando que el conteo de fibras explique por sí solo la señal.

#### 📊 Tabla Consolidada de Desempeño (Umbral Fijo $\tau = 0.5$)

| Rama / Estrategia | Modelo | Rep. | AUC agg. [IC 95 %] | **BA (Criterio Operativo)** | MCC | Sens. | Esp. |
| :--- | :--- | :---: | :---: | :---: | :---: | :---: | :---: |
| **Tabular Clásico ($N = 76$)** | **🏆 Regresión Logística $L_2$ (CV $5 \times 5$)** | 5 | `0.900` [0.797–0.977] | **`0.874`** | 0.721 | 0.914 | 0.833 |
| **Tabular Clásico ($N = 76$)** | **Solo Difusión ($32$ vars., LR $L_2$)** | 5 | `0.920` [0.832–0.981] | `0.865` | 0.694 | 0.897 | 0.833 |
| **Tabular Clásico ($N = 76$)** | **CV Anidada ($3 \times 5 \times 15$ conf.)** | 3 | `0.890` [0.797–0.963] | **`0.848`** | 0.644 | 0.862 | 0.833 |
| Tabular Clásico ($N = 76$) | KNN ($k = 5$) | 5 | `0.918` [0.841–0.974] | `0.863` | 0.741 | 0.948 | 0.778 |
| Tabular Clásico ($N = 76$) | XGBoost / Random Forest | 5 | `0.859` / `0.888` | `0.782` / `0.771` | 0.563 / 0.579 | 0.897 / 0.931 | 0.667 / 0.611 |
| Control Técnico ($N = 76$) | Conteo / Volumen / Superficie ($24$ vars.) | 5 | `0.702` [0.549–0.836] | `0.650` | 0.263 | 0.690 | 0.611 |
| **Referencia Imagen ($n = 66$)** | **Control Intensidad Global ($24$ vars., sin CNN)** | 5 | `0.886` [0.754–0.975] | **`0.871`** | 0.681 | 0.885 | 0.857 |
| **CNN · Estrategia A ($n = 66$)** | **◆ DenseNet121 (congelada + GAP)** | 5 | `0.837` [0.722–0.935] | **`0.702`** | 0.428 | 0.904 | 0.500 |
| CNN · Estrategia A ($n = 66$) | ResNet50V2 / VGG16 | 5 | `0.788` / `0.746` | `0.562` / `0.490` | 0.243 / −0.064 | 0.981 / 0.981 | 0.143 / 0.000 |
| **CNN · Estrategia B ($n = 66$)** | **◆ ResNet50V2 (afinado Adam)** | 1 | `0.760` [0.607–0.891] | **`0.630`** | 0.298 | 0.904 | 0.357 |
| **CNN · Estrategia B2 ($n = 66$)** | **◆ DenseNet121 (afinado SGD, *post hoc*)** | 1 | `0.802` [0.655–0.915] | **`0.598`** | 0.334 | 0.981 | 0.214 |
| Geométrica / PCA ($n = 66$) | Mejor modelo: Árbol de Decisión ($80$ vars.) | 5 | `0.790` [0.639–0.920] | `0.647` | 0.302 | 0.865 | 0.429 |

#### 🎯 Cuatro Conclusiones Clave (Valor Científico y de Negocio)
1. **Superioridad del enfoque tabular regularizado en muestras clínicas reducidas:** La Regresión Logística $L_2$ cumplió los $5/5$ criterios operativos ($p_{\text{perm}} = 0.001$), superó al control técnico ($\Delta\text{AUC} = +0.198$) y mantuvo $\text{BA} = 0.848$ en CV anidada y $10/12$ aciertos en reserva ciega ($\text{BA} = 0.889$).
2. **Auditoría crítica del Deep Learning (prevención de sobreingeniería):** Aunque las CNN congeladas superaron el azar ($p_{\text{Bonf.}} \in [0.006,\, 0.015]$), **ninguna de las 8 configuraciones CNN superó a la referencia de intensidad global** tras Holm–Bonferroni ($p_{\text{Holm}} \ge 0.075$) ni al modelo tabular sobre los $66$ sujetos comunes ($\text{AUC} = 0.929$; $\Delta\text{AUC}$ entre $-0.092$ y $-0.287$).
3. **Diagnóstico de descalibración y dominio difusional:** Las CNN sobreestimaron la probabilidad de clase positiva en controles ($0.564\text{–}0.752$ vs. $0.267$ en la referencia), desplomando la especificidad en $\tau = 0.5$. La equivalencia entre difusión tabular y brillo global ($\Delta\text{AUC} = -0.043$, sin diferencia distinguible) frente a la debilidad de forma aislada ($\text{BA} = 0.647\text{–}0.695$) demuestra que la señal dominante reside en la microestructura difusional.
4. **Aporte metodológico transferible:** El proyecto entrega un estándar auditable para proyectos de IA en salud con muestras pequeñas: validación agrupada por sujeto, controles negativos obligatorios, transparencia en decisiones *post hoc* y trazabilidad criptográfica.

---

## 🛠 Stack Tecnológico & Entorno Reproducible

* **Lenguaje y Core Científico:** Python `3.13`, NumPy `2.4.6`, Pandas `2.2.3`, SciPy `1.16.3`, Statsmodels `0.15.0`
* **Machine Learning Clásico:** scikit-learn `1.6.1`, XGBoost `3.4.1`, imbalanced-learn `0.14.2`, Joblib `1.6.0`
* **Deep Learning & Visión:** TensorFlow `2.21.0`, Keras `3.13.2` (`DenseNet121`, `ResNet50V2`, `VGG16`)
* **Neuroimagen & Visualización:** DSI Studio (`.tt.gz`, `.fz`), Matplotlib, Seaborn, Plotly

---

## 🔒 Gobernanza, Ética y Disponibilidad de Datos

* **Protección de Datos (Ley 1581 de 2012):** Los archivos originales de neuroimagen (`.tt.gz`, `.fz`, `*_tract_stat*.txt`), las proyecciones PNG (`COHORTE_76`) y los tensores procesados corresponden a datos clínicos seudonimizados (`E#`/`S#`) protegidos bajo acuerdo de confidencialidad y aval ético del **Centro de Estudios Cerebrales (CEC)** de la Universidad del Valle. **Ningún dato de paciente se aloja en este repositorio.**
* **Reproducibilidad:** Los cuadernos permiten reproducir el $100\,\%$ de las tablas, figuras y métricas verificando integridad mediante `manifiesto_sha256.csv`, `manifiesto_sha256_3b.csv` y `HASH_X = 87944f917e`.
* **Alcance:** Uso exclusivamente académico y exploratorio; no constituye un dispositivo médico ni sustituye la valoración clínica.

---

## 📬 Contacto Profesional

* **Autor:** Julián Andrés Fajardo Salcedo — Ingeniero Industrial | Candidato a M.Sc. en Analítica e Inteligencia de Negocios (Universidad del Valle)
* **Correo:** [andresfajardosalcedo@gmail.com](mailto:andresfajardosalcedo@gmail.com)
* **GitHub:** [github.com/julianfajardo494-max](https://github.com/julianfajardo494-max)
* **Repositorio Maestría:** [Maestria-Analitica-BI](https://github.com/julianfajardo494-max/Maestria-Analitica-BI)