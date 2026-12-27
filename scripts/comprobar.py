"""Repite las cuentas del informe. Solo necesita Python 3."""
import csv
import datetime
import pathlib
import re
import sys

RAIZ = pathlib.Path(__file__).resolve().parent.parent
fallos = []


def comprobar(texto, bien):
    print("bien " if bien else "MAL  ", texto)
    if not bien:
        fallos.append(texto)


def leer(nombre):
    with open(RAIZ / "datos" / nombre, encoding="utf-8") as f:
        return list(csv.DictReader(f))


def fecha(texto):
    return datetime.date.fromisoformat(texto)


def edad(nacimiento, dia):
    return dia.year - nacimiento.year - ((dia.month, dia.day) < (nacimiento.month, nacimiento.day))


terremoto = datetime.date(1698, 6, 20)
comprobar("El 20-6-1698 fue viernes", terremoto.weekday() == 4)
viaje = (datetime.date(1699, 6, 10) - datetime.date(1698, 11, 10)).days
comprobar(f"La carta tardó {viaje} días en llegar", viaje == 212)

familia = leer("familia.csv")
por_nombre = {p["nombre"]: p for p in familia}
comprobar("Escalera tenía 41 años", edad(fecha(familia[0]["nacimiento_o_bautismo"]), terremoto) == 41)
comprobar("María Rosa tenía 11 años", edad(fecha(familia[1]["nacimiento_o_bautismo"]), terremoto) == 11)
for hijo in familia[1:]:
    padre = por_nombre[hijo["padre_o_madre"]]
    nace = fecha(hijo["nacimiento_o_bautismo"])
    comprobar(
        f"{hijo['nombre']} nació después de la boda de sus padres",
        fecha(padre["matrimonio"]) < nace,
    )
    comprobar(f"{hijo['nombre']} es de la generación siguiente", int(hijo["generacion"]) == int(padre["generacion"]) + 1)

egred = sum(int(r["minimo"]) for r in leer("muertos.csv") if r["fuente"] == "Egred")
comprobar(f"Egred suma {egred} muertos en Latacunga y sus pueblos", egred == 3500)


def llano(texto):
    return re.sub(r"[\s>]+", " ", texto.replace("\\", "")).lower()


carta = llano((RAIZ / "transcripcion.md").read_text(encoding="utf-8"))
for cita in (
    "a la vna y media de la mañana",
    "teniendo cassi ya libre y desenterrado, vino otro temblor tan grande como el primero",
    "le absolvio tres vezes",
    "tan solamente vn negro bosal",
    "mi muger y tres hijos",
    "trese personas y entre ellas siete esclavos",
    "sin aver mas cura, ni sacristan, que yo",
    "veinte y dos pueblos de indios",
    "disen pasan de catorze mill",
    "la corregidora nueba",
    "veinte y dos años que ha que pase a estos reynos",
):
    comprobar(f"La carta dice «{cita}»", cita in carta)

for md in sorted(RAIZ.glob("*.md")):
    for enlace in re.findall(r"\]\(([^)]+)\)", md.read_text(encoding="utf-8")):
        if not enlace.startswith("http"):
            if not (RAIZ / enlace.split("?")[0]).exists():
                comprobar(f"Enlace roto en {md.name}: {enlace}", False)

print("Todo cuadra." if not fallos else f"{len(fallos)} fallos.")
sys.exit(bool(fallos))
