# Actividad 0 · Equipo e ideas de producto

## Equipo

| Integrante | Usuario de GitHub |
|---|---|
| Lucía Yan Rosell | @luciayanrosellm-cpu |
| William Wagner | @wagner97487 |
| Marina Cañizo | @MariCanizo |
| Rocío Ortega | @rocioortegaaz |

**Idea elegida:** Propuesta 3 · Asistente de movilidad cotidiana en Valencia (ver [01_python.md](01_python.md)).


# WALLET – Sistema de finanzas personales.

Wallet es una aplicación de finanzas personales que busca ayudar a las personas a tener un mayor control sobre sus ingresos, gastos y metas de ahorro. Actualmente, ya contamos con una primera versión funcional (MVP), que incluye un cliente web desarrollado en React con adaptacion responsive y desplegado en Vercel, además de un backend desarrollado con Express. Esta app permite realizar las operaciones básicas para gestionar las finanzas personales y se puede probar en el siguiente enlace: https://w-wallet-web.vercel.app/

Usuario: evaluador

Clave: Credenciales de prueba disponibles bajo petición al equipo.

La idea para la siguiente etapa es evolucionar el proyecto desarrollando un nuevo backend con Django e incorporar herramientas de Data Science. Buscamos que la aplicación no se limite a registrar ingresos y gastos, sino que también permita analizar los hábitos de consumo, detectar patrones, estimar gastos futuros y ofrecer recomendaciones que ayuden a los usuarios a entender mejor cómo utilizan su dinero.


2. Problema y usuario
A muchas personas les cuesta llevar un control de sus finanzas porque no siempre tienen claro cuánto dinero gastan al mes, en qué se les va la mayor parte de sus ingresos o cuánto podrían ahorrar. Aunque conocen sus ingresos y gastos, no siempre tienen una visión clara de cómo están manejando su dinero.
Actualmente, suelen recurrir a hojas de Excel, aplicaciones bancarias o incluso anotaciones personales para organizar sus cuentas. Estas opciones sirven para consultar los movimientos, pero se quedan algo cortas cuando se trata de analizar los gastos, encontrar patrones o tener una idea de cómo puede evolucionar su situación económica en los próximos meses.
Usuarios objetivo:
* Personas que quieren organizar mejor sus finanzas personales.
* Jóvenes trabajadores y estudiantes que empiezan a gestionar sus propios ingresos.
* Personas que buscan reducir gastos y establecer objetivos de ahorro.


3. Uso y valor
Un usuario utiliza Wallet para registrar sus ingresos y gastos durante el mes. Al principio de cada mes establece un presupuesto y una meta de ahorro, pero a medida que pasan los días no siempre tiene claro si está gastando más de lo previsto o si podrá cumplir sus objetivos.
Con la información que ha ido registrando, Wallet podría mostrarle cómo va evolucionando su presupuesto, cuánto dinero le queda disponible y si mantiene un ritmo de gastos que le permitirá llegar a final de mes sin problemas.
Además, mediante el análisis de sus movimientos anteriores, la aplicación podría estimar los gastos de las próximas semanas y ayudarle a anticipar situaciones en las que podría quedarse corto de dinero.
El objetivo es que el usuario no tenga que esperar hasta final de mes para darse cuenta de cómo ha gestionado su dinero, sino que pueda consultar su situación en cualquier momento y hacer pequeños ajustes cuando sea necesario.


4. Datos
La principal fuente de datos de Wallet será la información que introduzcan manualmente los usuarios en la aplicación. Actualmente, ya es posible registrar ingresos y gastos, indicando datos como el importe, la fecha y la categoría de cada movimiento. Esta información será la base para desarrollar los análisis y las funcionalidades de Data Science.
Por el momento, no contamos con otras fuentes de datos integradas en la aplicación, por lo que los registros manuales serán nuestra única fuente de información propia. Sin embargo, estamos considerando algunas alternativas que podrían servir como complemento para el desarrollo y las pruebas del proyecto.
Fuentes de datos candidatas:
* Datos de la propia aplicación: ingresos, gastos, fechas, categorías y presupuestos registrados manualmente por los usuarios. Es la única fuente de datos disponible actualmente y será la principal para analizar el comportamiento financiero individual.
* Datos sintéticos: si inicialmente no disponemos de suficientes registros, podríamos generar movimientos financieros ficticios para simular distintos perfiles de usuarios y probar los modelos.


5. Primera versión o MVP

  * Registro de ingresos y gastos.
  * Clasificación de movimientos por categorías.
  * Dashboard con estadísticas y gráficos.
  * Análisis de gastos por mes y categoría.
  * Un modelo básico para predecir los gastos al finalizar el mes.
  * Alertas cuando el usuario se aproxime o supere su presupuesto.
Tecnologías candidatas: Python, Django, PostgreSQL, Pandas, Scikit-learn y React.

6. Viabilidad y dudas
La principal dificultad consiste en disponer de suficientes datos históricos y de calidad para construir predicciones fiables.
También habría que comprobar si los patrones de gasto de una persona son suficientemente estables como para anticipar su comportamiento futuro.





# Idea · StockSense: previsión de demanda y planificación de stock

**Descripción.** Herramienta para pymes de distribución o retail que prevé la demanda de cada producto y recomienda cuándo y cuánto pedir para no quedarse sin existencias ni acumular stock de más.

**Problema y usuario.** El responsable de compras o de almacén de una pyme. Hoy suele pedir por intuición o con reglas fijas en Excel ("pido cuando quedan X unidades"), lo que provoca roturas en los picos y exceso de stock en las épocas flojas.

**Uso y valor.** Cada lunes, el responsable abre la herramienta y ve qué productos están por debajo de su punto de pedido, cuánto conviene pedir de cada uno y la previsión de las próximas semanas. Con eso prepara el pedido en minutos y con menos riesgo de rotura.

**Datos.**
- **M5 Forecasting (Walmart, Kaggle):** ventas diarias reales de unos 3.000 productos en 10 tiendas durante más de 5 años, con precios y calendario de eventos. *Hipótesis:* falta confirmar la descarga y revisar si las normas de la competición permiten el uso académico y la publicación de muestras.
- Alternativas si M5 falla: Favorita (Kaggle) u Online Retail II (UCI).
- **Restricciones:** no hay datos personales. M5 no incluye stock, coste ni plazo de proveedor: se simularían con supuestos explícitos y documentados.

**MVP.** Para una tienda y un conjunto acotado de productos (unos 100): previsión semanal de demanda comparando modelos con un baseline sencillo, cálculo del stock de seguridad y del punto de pedido, lista de pedidos sugeridos y una simulación que compare el stock y el nivel de servicio frente a una regla simple. Fuera por ahora: gestión de almacenes, personal y turnos, y varias tiendas a la vez.

**Viabilidad y dudas.** La duda principal es si el modelo mejora de forma útil a un baseline simple, como "la misma semana del año anterior", y si esa mejora se traduce en menos stock con el mismo nivel de servicio. También hay que validar que los supuestos simulados (coste, plazo, stock inicial) no condicionan el resultado.

*Propuesta de Lucía Yan Rosell.*




# Propuesta 3 · Asistente de movilidad cotidiana en Valencia

### 1. Título y descripción
Una aplicación para ayudar a residentes y turistas en Valencia a organizar sus desplazamientos y actividades según la meteorología y la información de movilidad disponible.
El usuario introduce lugares y horarios y consulta información relevante para decidir si mantener su planificación, revisar un horario o considerar otra opción de desplazamiento.

### 2. Problema y usuario
Residentes y turistas necesitan anticipar cómo la lluvia, el viento y la disponibilidad del transporte pueden afectar a sus desplazamientos y actividades.
Actualmente deben consultar distintas aplicaciones y páginas para conocer la previsión meteorológica, encontrar bicicletas disponibles y comprobar el tráfico. Después deben relacionar esa información con su planificación.
El producto busca reducir la incertidumbre, el tiempo dedicado a organizar los desplazamientos y los contratiempos evitables.

### 3. Uso y valor
**Ejemplo de una persona residente:** introduce los trayectos casa–trabajo–gimnasio y sus horarios. Consulta las condiciones meteorológicas previstas y las estaciones de Valenbisi próximas, con bicicletas y anclajes disponibles. Si se espera lluvia durante uno de los desplazamientos, puede valorar revisar su horario o planificación y además cambiar de medio de transporte.
**Ejemplo de una persona turista:** organiza una visita a la playa. Consulta la previsión de viento y lluvia para esa ubicación y horario, junto con las opciones de movilidad disponibles. Esta información le permite valorar cambiar la hora de la visita o elegir otra actividad.
El valor consiste en reunir información dispersa y relacionarla con los lugares, horarios y necesidades del usuario. Las recomendaciones no garantizarán la seguridad y tendrán en cuenta los avisos oficiales disponibles.

### 4. Datos y fuentes candidatas

| Fuente | Información necesaria | Estado del acceso |
|---|---|---|
| [AEMET OpenData](https://www.aemet.es/es/datos_abiertos/AEMET_OpenData) | Predicciones meteorológicas y avisos oficiales. | Servicio identificado; pendiente de validar los productos concretos y sus requisitos de acceso. |
| [Open-Meteo](https://open-meteo.com/en/docs) | Previsión por coordenadas: precipitación, viento y temperatura. | Alternativa candidata; se comprobó una consulta de datos históricos, pero falta validar las consultas previstas para el producto. |
| [Valenbisi — Datos abiertos del Ayuntamiento](https://opendata.vlci.valencia.es/dataset/valenbisi-disponibilitat-valenbisi-dsiponibilidad) | Ubicación de estaciones, bicicletas disponibles, anclajes libres y fecha de actualización. | Acceso JSON comprobado el 5 de noviembre de 2026. El portal declara actualización cada 10 minutos. |
| [Estado del tráfico de Valencia](https://opendata.vlci.valencia.es/dataset/estat-transit-temps-real-estado-trafico-tiempo-real) | Estado de circulación por tramos: fluido, denso, congestionado o cortado. | Fuente y recursos identificados; pendiente de probar su integración. El portal declara actualización cada 3 minutos. |

**Condiciones de uso y privacidad**
- Open-Meteo ofrece acceso gratuito para uso no comercial, sujeto a límites y condiciones.
- Se comprobarán las condiciones específicas de los productos seleccionados de AEMET.
- No se ha confirmado un histórico público de disponibilidad de Valenbisi; una función predictiva podría requerir recopilar observaciones.

### 5. Primera versión o MVP
El alcance definitivo se concretará después del feedback del profesor (y equipo) y de comprobar la viabilidad de las fuentes. Se consideran tres versiones alternativas o evolutivas:

| Versión | Funciones principales |
|---|---|
| **MVP 1 · Planificar un trayecto** | Introducir origen, destino y horario; consultar meteorología y estaciones cercanas con disponibilidad actual. |
| **MVP 2 · Anticipar disponibilidad** | Añadir una estimación de bicicletas y anclajes para la hora prevista del desplazamiento, condicionada a disponer de histórico suficiente. |
| **MVP 3 · Organizar el día** | Introducir varios lugares y horarios, visualizar los trayectos del día e identificar cuáles conviene revisar ante cambios meteorológicos. |

La preferencia inicial del equipo se centra en los MVP 1 y 3. La función predictiva propia se definirá durante la validación de los datos y del alcance académico.

**Fuera del alcance inicial:** integración con calendarios, reservas, cálculo de rutas optimizadas, predicción de accidentes e integración con metro u otros transportes cuyos datos no se hayan confirmado.

#### Bocetos de las tres versiones
<img width="1536" height="1024" alt="Movilidad cotidiana_ tres prototipos en Valencia" src="https://github.com/user-attachments/assets/f2e1ffd1-0a91-49a9-96cd-3c33eb33f203" />

*Prototipos conceptuales con datos ficticios. Ilustran posibles versiones del producto; no representan funciones ya implementadas ni un alcance definitivo.*

### 6. Viabilidad y dudas
La principal dificultad será integrar fuentes con diferentes frecuencias de actualización y convertir sus datos en información útil para el usuario.

Antes de confirmar el alcance, comprobaremos:
- Acceso, continuidad, cobertura y condiciones de reutilización de las fuentes.
- Calidad de los datos y detección de información desactualizada.
- Correspondencia entre ubicaciones, horarios y previsiones meteorológicas.
- Utilidad de las funciones para residentes y turistas.
- Disponibilidad de histórico si se incorpora una función predictiva.
- Funcionamiento del producto cuando una fuente no esté disponible.

El proyecto comenzará con un ámbito limitado a Valencia y un conjunto reducido de funciones, ampliable según los resultados y el feedback recibido.
