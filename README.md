# Simulación oceánica ChileNorte 2019 con CROCO

<p align="justify">Se configuró y ejecutó una simulación histórica del océano frente al norte de Chile para el periodo comprendido entre enero y diciembre de 2019. Se utilizó CROCO v2.1.3 junto con CROCO Tools v2.1.1, forzamiento atmosférico ERA5 y la reanálisis oceánica GLORYS de Copernicus Marine.</p>

## Área de estudio y configuración

<p align="justify">El dominio ChileNorte abarca de 74,0° a 69,5° O y de 25,5° a 17,45° S. Comprende el océano frente a Arica, Iquique, Tocopilla, Antofagasta y Taltal. La grilla empleada tiene 105 × 55 puntos horizontales y 32 niveles verticales sigma; esta representación sigue la batimetría y ubica los niveles verticales según la profundidad local. Las coordenadas y dimensiones se comprobaron en los archivos de salida de la simulación. El área de estudio se refiere al dominio numérico, no a los límites administrativos de las regiones.</p>

## Métodos de preparación y ejecución

<p align="justify">Se preparó el experimento ChileNorte con CROCO Tools v2.1.1 y se ejecutó el modelo oceánico CROCO v2.1.3 en el supercomputador Leftraru Epu del Laboratorio Nacional de Computación de Alto Rendimiento (NLHPC), alojado en la Universidad de Chile. Se emplearon datos atmosféricos ERA5 y campos oceánicos GLORYS de Copernicus Marine para el forzamiento y las condiciones del modelo. La preparación de entradas y los análisis asociados utilizaron MATLAB y Python; las ejecuciones se enviaron mediante el gestor de trabajos Slurm. Se comprobaron los registros de ejecución, los archivos NetCDF y los reinicios antes de procesar los resultados.</p>

<p align="justify">La simulación produjo doce archivos mensuales de promedios, con 730 registros semidiarios en total. Se revisaron las fechas internas de cada archivo y se comprobó que el archivo de reinicio final corresponde al 1 de enero de 2020. Los archivos originales se conservaron como respaldo del experimento.</p>

## Procesamiento en Python

<p align="justify">Se desarrolló un <a href="scripts/preparar_resumen.py">programa de preparación de datos</a> que lee los doce archivos NetCDF de CROCO, comprueba que cada registro corresponda a su mes de 2019 y calcula promedios mensuales de temperatura y salinidad en la capa sigma superior. El programa reúne las coordenadas, la profundidad del fondo, la máscara mar-tierra y las fechas en un archivo comprimido de 0,36 MB. Para leer las salidas NetCDF3 se utiliza un <a href="scripts/netcdf3_read.py">lector de solo lectura</a>. El archivo derivado se comparó con el resumen previo: coordenadas, temperatura y salinidad coinciden exactamente.</p>

## Visualización de 2019

![Animación mensual de temperatura, salinidad y corrientes superficiales simuladas frente al norte de Chile durante 2019](ChileNorte_2019_12_meses.gif)

<p align="justify">Se preparó un resumen mensual compacto y un <a href="notebooks/CROCO_ChileNorte_2019_Colab_corrientes.ipynb">cuaderno reproducible en Google Colab</a> para representar la temperatura y la salinidad de la capa más próxima a la superficie durante los doce meses. El cuaderno contiene además el procesamiento de las componentes de velocidad de las salidas originales para representar la rapidez y dirección de las corrientes. El diseño cartográfico del cuaderno incorpora escalas de color, unidades, costa y nombres de ciudades del área de estudio.</p>

<p align="justify">El cuaderno organiza los doce promedios mensuales en una animación y mantiene una misma escala de color para cada variable. «Superficie» se refiere a la última capa sigma del modelo, cuyo centro se encuentra próximo a la superficie oceánica. Las figuras representan campos simulados.</p>

## Reproducibilidad

<p align="justify">El programa de Python utiliza como entrada los doce archivos mensuales `croco_avg*.nc` de 2019 y produce el resumen disponible en <a href="data/ChileNorte_2019_promedios_mensuales.npz"><code>data/</code></a>. El cuaderno de Colab utiliza ese resumen para los mapas de temperatura y salinidad. El cálculo de corrientes lee las variables <code>u</code> y <code>v</code> de los NetCDF originales. Estos archivos de mayor tamaño se conservan fuera del repositorio.</p>

```text
python scripts/preparar_resumen.py RUTA_A_LOS_NETCDF data/ChileNorte_2019_promedios_mensuales.npz
```

## Archivos

- [Animación mensual de 2019](ChileNorte_2019_12_meses.gif)
- [Cuaderno de visualización](notebooks/CROCO_ChileNorte_2019_Colab_corrientes.ipynb)
- [Resumen mensual para Colab](data/ChileNorte_2019_promedios_mensuales.npz)
- [Programa de preparación del resumen](scripts/preparar_resumen.py)
- [Lector NetCDF3](scripts/netcdf3_read.py)

## Referencias técnicas y fuentes de entrada

<p align="justify">La <a href="https://croco-ocean.gitlabpages.inria.fr/croco_doc/">documentación oficial de CROCO 2.1.3</a> describe el sistema de modelación y sus herramientas; el apartado de <a href="https://croco-ocean.gitlabpages.inria.fr/croco_doc/model/model.grid.html">grilla y coordenadas</a> explica la representación vertical sigma. El forzamiento atmosférico provino de <a href="https://cds.climate.copernicus.eu/datasets/reanalysis-era5-single-levels">ERA5, datos horarios de superficie</a> (DOI: 10.24381/cds.adbb2d47). Las entradas oceánicas procedieron del producto <a href="https://data.marine.copernicus.eu/product/GLOBAL_MULTIYEAR_PHY_001_030/description">Global Ocean Physics Reanalysis, GLORYS12V1</a> de Copernicus Marine (DOI: 10.48670/moi-00021; conjunto diario <code>cmems_mod_glo_phy_my_0.083deg_P1D-m</code>).</p>

## Agradecimientos

<p align="justify">Este trabajo se desarrolló a partir de los conocimientos adquiridos en el curso «Modelación Biofísica del Océano», realizado en noviembre de 2026 en el campus Huayquique de la Universidad Arturo Prat, Iquique. Agradezco a la Dra. Odette Vergara, investigadora de la Universidad de Concepción, por la organización del curso, y a todos los profesores, incluida ella, por las clases teóricas y prácticas impartidas durante esa semana. Agradezco también al <a href="https://www.nlhpc.cl/infraestructura/">NLHPC</a> por facilitar el acceso a su infraestructura de cómputo.</p>


