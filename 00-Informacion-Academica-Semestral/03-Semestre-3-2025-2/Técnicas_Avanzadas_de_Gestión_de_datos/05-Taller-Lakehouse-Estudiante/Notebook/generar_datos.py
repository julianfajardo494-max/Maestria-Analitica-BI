"""Genera datos_taller5.zip con datos sintéticos para el Taller 5 (RetailNova)."""
import os, sys, shutil, zipfile
import numpy as np
import pandas as pd

rng = np.random.default_rng(2026)
OUT = sys.argv[1] if len(sys.argv) > 1 else 'datos_taller5'
shutil.rmtree(OUT, ignore_errors=True)
os.makedirs(OUT)

# ---------- maestros ----------
tiendas = pd.DataFrame([
    ('BOG-01', 'Bogotá', 'Centro'), ('BOG-02', 'Bogotá', 'Centro'), ('BOG-03', 'Bogotá', 'Centro'),
    ('MED-01', 'Medellín', 'Antioquia'), ('MED-02', 'Medellín', 'Antioquia'),
    ('CAL-01', 'Cali', 'Pacífico'), ('CAL-02', 'Cali', 'Pacífico'),
    ('BAQ-01', 'Barranquilla', 'Caribe'), ('CTG-01', 'Cartagena', 'Caribe'),
    ('BUC-01', 'Bucaramanga', 'Oriente'), ('WEB-01', 'En línea', 'Digital'),
], columns=['tienda', 'ciudad', 'region'])
tiendas.to_csv(f'{OUT}/tiendas.csv', index=False)

categorias = {
    'Despensa': (3000, 25000), 'Bebidas': (2500, 18000), 'Aseo': (4000, 30000),
    'Lácteos': (2500, 15000), 'Hogar': (15000, 120000), 'Electrónica': (60000, 900000),
    'Cuidado personal': (5000, 45000),
}
filas = []
n = 1
for cat, (lo, hi) in categorias.items():
    for _ in range(12):
        filas.append((f'P{n:04d}', f'{cat} artículo {n}', cat, int(round(rng.uniform(lo, hi), -2))))
        n += 1
productos = pd.DataFrame(filas, columns=['codigo_producto', 'nombre', 'categoria', 'precio'])
productos.to_csv(f'{OUT}/productos.csv', index=False)

tiendas_pos = tiendas['tienda'][tiendas['tienda'] != 'WEB-01'].to_numpy()
peso_tienda = np.array([14, 11, 9, 12, 8, 10, 7, 9, 6, 5], dtype=float); peso_tienda /= peso_tienda.sum()
peso_cat = {'Despensa': 30, 'Bebidas': 20, 'Aseo': 12, 'Lácteos': 18, 'Hogar': 6, 'Electrónica': 2, 'Cuidado personal': 10}
w = productos['categoria'].map(peso_cat).to_numpy(dtype=float); w /= w.sum()
codigos = productos['codigo_producto'].to_numpy()
clientes = np.array([f'CC{10000000 + i}' for i in range(1, 4001)])

ticket_n = 7000000

def dia(fecha, n_tickets, tienda_fija=None):
    """Genera las líneas de venta de un día."""
    global ticket_n
    out = []
    for _ in range(n_tickets):
        ticket_n += 1
        tienda = tienda_fija or rng.choice(tiendas_pos, p=peso_tienda)
        cliente = rng.choice(clientes) if rng.random() < 0.7 else ''
        for linea in range(1, rng.integers(1, 6) + 1):
            out.append((fecha, f'T-{ticket_n}', linea, tienda, rng.choice(codigos, p=w),
                        cliente, int(rng.choice([1, 1, 1, 2, 2, 3, 4, 6]))))
    return out

cols = ['fecha', 'ticket', 'linea', 'tienda', 'codigo_producto', 'documento_cliente', 'cantidad']

# ---------- julio: un solo archivo ----------
julio = []
for d in pd.date_range('2026-07-01', '2026-07-31'):
    julio += dia(d.strftime('%Y-%m-%d'), int(rng.integers(1550, 1750)))
julio = pd.DataFrame(julio, columns=cols)
# El cliente del ejercicio de Habeas Data compra en julio y en agosto.
julio.loc[julio['ticket'].isin(['T-7000010', 'T-7000500', 'T-7020000']), 'documento_cliente'] = 'CC10000123'
# T-7000006 debe tener al menos 2 líneas (se corrige su línea 2).
t6 = julio[julio['ticket'] == 'T-7000006']
if len(t6) < 2:
    base = t6.iloc[0].copy(); base['linea'] = 2; base['codigo_producto'] = 'P0005'; base['cantidad'] = 2
    julio = pd.concat([julio, base.to_frame().T]).sort_values(['fecha', 'ticket', 'linea'], kind='stable')
julio.to_csv(f'{OUT}/ventas_pos_2026-07.csv', index=False)

# ---------- correcciones de julio: 40 líneas corregidas + 12 nuevas ----------
corr = julio.sample(40, random_state=7)
corr = pd.concat([corr, julio[(julio['ticket'] == 'T-7000006') & (julio['linea'] == 2)]]).drop_duplicates(['ticket', 'linea'])
corr['cantidad'] = corr['cantidad'].astype(int) + rng.integers(1, 4, len(corr))
corr.loc[(corr['ticket'] == 'T-7000006') & (corr['linea'] == 2), 'cantidad'] = 12
nuevas = julio.drop_duplicates('ticket').sample(12, random_state=8).copy()
nuevas['linea'] = 99
nuevas['cantidad'] = 1
pd.concat([corr, nuevas]).sort_values(['fecha', 'ticket', 'linea']).to_csv(f'{OUT}/correcciones_2026-07.csv', index=False)

# ---------- agosto: un archivo por día + un reenvío del 15 ----------
for d in pd.date_range('2026-08-01', '2026-08-31'):
    df = pd.DataFrame(dia(d.strftime('%Y-%m-%d'), int(rng.integers(1550, 1800))), columns=cols)
    if d.day == 3:
        df.loc[df.index[:3], 'documento_cliente'] = 'CC10000123'
    df.to_csv(f'{OUT}/ventas_pos_{d:%Y-%m-%d}.csv', index=False)
    if d.day == 15:
        df.to_csv(f'{OUT}/ventas_pos_{d:%Y-%m-%d}_reenvio.csv', index=False)

# ---------- septiembre: tienda en línea, formato nuevo ----------
web = pd.DataFrame(dia('2026-09-01', 400, tienda_fija='WEB-01'), columns=cols)
web = web.rename(columns={'cantidad': 'unidades'})
web['canal'] = rng.choice(['app', 'web'], len(web), p=[0.6, 0.4])
web.to_csv(f'{OUT}/ventas_web_2026-09-01.csv', index=False)

# ---------- zip (archivos en la raíz, sin carpeta) ----------
zip_path = f'{OUT}.zip'
with zipfile.ZipFile(zip_path, 'w', zipfile.ZIP_DEFLATED) as z:
    for a in sorted(os.listdir(OUT)):
        z.write(f'{OUT}/{a}', a)
print(len(os.listdir(OUT)), 'archivos |', round(os.path.getsize(zip_path) / 1e6, 1), 'MB ->', zip_path)
