"""Spanish numbers as words, so that a heard "5.000" equals a written "cinco mil".  any python.   words("5.000 euros") -> "cinco mil euros" """
import re
U = "cero uno dos tres cuatro cinco seis siete ocho nueve diez once doce trece catorce quince dieciseis diecisiete dieciocho diecinueve veinte veintiuno veintidos veintitres veinticuatro veinticinco veintiseis veintisiete veintiocho veintinueve".split()
T = "x x x treinta cuarenta cincuenta sesenta setenta ochenta noventa".split(); H = "x ciento doscientos trescientos cuatrocientos quinientos seiscientos setecientos ochocientos novecientos".split()
def say(n):
    if n < 30: return U[n]
    if n < 100: return T[n // 10] + (f" y {U[n % 10]}" if n % 10 else "")
    if n == 100: return "cien"
    if n < 1000: return H[n // 100] + (" " + say(n % 100) if n % 100 else "")
    if n < 10 ** 6: a, b = divmod(n, 1000); return ("" if a == 1 else re.sub(r"veintiuno$", "veintiun", re.sub(r"\buno$", "un", say(a))) + " ") + "mil" + (" " + say(b) if b else "")
    a, b = divmod(n, 10 ** 6); return ("un millon" if a == 1 else re.sub(r"uno$", "un", say(a)) + " millones") + (" " + say(b) if b else "")
def words(t):
    t = re.sub(r"(?<=\d)[. ](?=\d{3}\b)", "", t); t = re.sub(r"(\d+),(\d+)", lambda m: f"{say(int(m[1]))} coma {say(int(m[2]))}", t).replace("%", " por ciento").replace("€", " euros")
    return re.sub(r"\d+", lambda m: say(int(m[0])) if len(m[0]) < 10 else m[0], t)
if __name__ == "__main__":
    for a, b in (("5.000 euros", "cinco mil euros"), ("Hace 10 años", "Hace diez años"), ("21.500", "veintiun mil quinientos"), ("1.250.000 €", "un millon doscientos cincuenta mil  euros"), ("en 2026", "en dos mil veintiseis"), ("100", "cien"), ("131", "ciento treinta y uno"), ("3,5 %", "tres coma cinco  por ciento"), ("31.000", "treinta y un mil")): assert words(a) == b, (a, words(a))
    print("ok")
