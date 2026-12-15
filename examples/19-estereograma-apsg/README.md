# Ejemplo 19: estereograma con apsg

Todo es inventado. `python main.py [carpeta]` arma tres familias de juntas (25 cada una), las pasa a apsg con
`to_apsg` y dibuja con `apsg.StereoNet` los polos, la densidad y el plano medio de cada familia (`estereograma.png`).
Luego trae los planos medios de vuelta con `from_apsg` y hace en RockMassPy lo que apsg no hace: Fisher del núcleo,
cinemática de Markland contra una cara de 180/70 y el factor de seguridad de la cuña F1 x F2. Imprime solo números.

Requiere `pip install rockmasspy[apsg]` (Python 3.12 o superior). Las zonas críticas de Markland se dibujan con
`rockmasspy.viz.plot_stereonet`; apsg no las tiene.
