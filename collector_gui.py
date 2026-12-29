============================================================          ← нет # → SyntaxError
1. БАЗОВЫЕ ФУНКЦИИ И ГЕОМЕТРИЯ
============================================================

def cone_height(D0: float) -> float:
if D0 < 100:                                                          ← нет отступа → IndentationError

def bend_polys(b):
 " " "2D-контуры..." " "                                              ← битый docstring → SyntaxError
E, u, x, Rb, half = b[ "E "], b[ "u "], b[ "x "], b[ "Rb "], b[ "D "] ← пробелы в ключах → KeyError

class CollectorApp:
def init(self, root):                                                 ← нет __ → класс не инициализируется

if name == "main":                                                    ← нет __ → скрипт не стартует
        raise ValueError(f"Недопустимый D0={D0}: меньше 100 мм")
    if 100 <= D0 <= 250:
        return 350.0
    if 250 < D0 < 850:
        return D0 + 250.0
    return 1100.0

# Отводы: диаметр -> радиус поворота по оси, мм
BEND_RADII = {
    100: 200, 120: 180, 140: 210, 150: 225, 160: 240, 180: 270, 200: 300,
    220: 400, 250: 440, 280: 460, 300: 480, 320: 500, 350: 520, 380: 540,
    400: 560, 420: 560, 450: 580, 480: 600, 500: 620, 520: 620, 550: 660,
    580: 640, 600: 800, 620: 800, 650: 820, 680: 750, 700: 900, 720: 960,
    750: 960, 780: 1100, 800: 1100, 820: 1040, 850: 1040, 880: 1040,
    900: 1100, 950: 1100, 1000: 1100, 1100: 1100, 1200: 1100,
}
COLLAR_H = 30.0   # высота жёлтого кольца
COLLAR_T = 3.0    # выступ жёлтого кольца за диаметр на сторону
RING_H = 100.0    # длина прямого кольца на выходе

def make_bend(out, center_side):
    """
    Отвод на выходе. (от) — ось становится перпендикулярна оси входа,
    (отвн) — параллельна ей. Возвращает None, если отвод не нужен.
    """
    mod = out.get("mod", "")
    if mod not in ("(от)", "(отвн)"):
        return None
    if out["kind"] == "vertical":
        tilt, side = 0.0, center_side
        cx, cz = 0.0, out["z_top"]
    else:
        tilt, side = out["angle"], out["side"]
        cx, cz = out["Cx"], out["Cz"]
    sweep = 90.0 - tilt if mod == "(от)" else tilt
    if sweep < 0.01:
        return None
    D = 2.0 * out["R"]
    if D not in BEND_RADII:
        raise ValueError(f"Нет отвода для диаметра {D:g} в таблице стандартов")
    outward = 1 if side == "R" else -1
    turn = outward if mod == "(от)" else -outward   # +1 вправо, -1 влево
    rot = outward * tilt                            # поворот ПСК вокруг Y
    t = math.radians(rot)
    u = (math.sin(t), math.cos(t))                  # ось выхода
    x = (math.cos(t), -math.sin(t))                 # ось X повёрнутой ПСК
    return {
        "D": D, "Rb": float(BEND_RADII[D]), "sweep": sweep,
        "turn": turn, "rot": rot, "u": u, "x": x,
        "E": (cx + RING_H * u[0], cz + RING_H * u[1]),
    }

def bend_polys(b):
    """2D-контуры отвода и жёлтого кольца для превью."""
    E, u, x, Rb, half = b["E"], b["u"], b["x"], b["Rb"], b["D"] / 2.0
    n = (b["turn"] * x[0], b["turn"] * x[1])        # в сторону центра изгиба
    O = (E[0] + Rb * n[0], E[1] + Rb * n[1])
    def arc(r, k, steps=24):
        a = math.radians(b["sweep"] * k / steps)
        return [O[0] + r * (-n[0] * math.cos(a) + u[0] * math.sin(a)),
                O[1] + r * (-n[1] * math.cos(a) + u[1] * math.sin(a))]
    body = ([arc(Rb + half, k) for k in range(25)]
            + [arc(Rb - half, k) for k in range(24, -1, -1)])
    w = half + COLLAR_T
    collar = [[E[0] + i * w * x[0] - h * u[0], E[1] + i * w * x[1] - h * u[1]]
              for i, h in ((-1, COLLAR_H), (1, COLLAR_H), (1, 0.0), (-1, 0.0))]
    return [{"pts": body, "fill": "#dcefdc"}, {"pts": collar, "fill": "#ffd400"}]

def rect(x1, y1, x2, y2):
    return [[x1, y1], [x2, y1], [x2, y2], [x1, y2]]

def fmt_d(D: float, mod: str) -> str:
    if abs(D - round(D)) < 1e-6:
        s = str(int(round(D)))
    else:
        s = f"{D:.1f}"
    return s + (mod or "")

def make_output_2d(D0, P, D, angle_deg, side, offset60):
    """
    Строит 2D-геометрию одного наклонного выхода.
    side: 'L' или 'R'.
    P: [x, z] — точка привязки (внутренний нижний угол, если offset60=False,
    либо точка предыдущего наружного нижнего угла, если offset60=True).
    """
    a = math.radians(angle_deg)
    if side == 'L':
        ux, uz = -math.sin(a), math.cos(a)
        vx, vz = -math.cos(a), -math.sin(a)
    else:
        ux, uz = math.sin(a), math.cos(a)
        vx, vz = math.cos(a), -math.sin(a)
    off = 60.0 if offset60 else 0.0
    Qx = P[0] + off * vx
    Qz = P[1] + off * vz
    Wx = Qx + D * vx
    Wz = Qz + D * vz
    Q1x = Qx + 100.0 * ux
    Q1z = Qz + 100.0 * uz
    W1x = Wx + 100.0 * ux
    W1z = Wz + 100.0 * uz
    Q = [Qx, Qz]
    W = [Wx, Wz]
    Q1 = [Q1x, Q1z]
    W1 = [W1x, W1z]
    if side == 'L':
        cone = [[-D0 / 2, 100], [D0 / 2, 100], Q, W]
    else:
        cone = [[-D0 / 2, 100], [D0 / 2, 100], W, Q]
    ring = [Q, W, W1, Q1]
    C = [(Qx + Wx) / 2.0, (Qz + Wz) / 2.0]
    drop = (off + D) * math.sin(a)
    return {
        "Q": Q, "W": W, "Q1": Q1, "W1": W1,
        "cone": cone, "ring": ring,
        "outerBottom": W,
        "C": C, "R": D / 2.0,
        "angle": angle_deg, "side": side,
        "drop": drop, "D": D,
    }

# ============================================================
# 2. СБОРКА ГЕОМЕТРИИ ПО ТИПАМ
# ============================================================
def compute_geometry(cfg):
    """
    cfg:
      type: 'standard' | 'y' | 'multi'
      D0: float
      ...
    Возвращает dict с polys, red_lines, hc, d0, labels, title, blkname, outputs_3d
    """
    t = cfg["type"]
    D0 = cfg["D0"]
    Hc = cone_height(D0)
    polys = []
    red_lines = []
    labels = []
    outputs_3d = []
    if t == "standard":
        angles = [cfg["angle2"]]
    elif t == "y":
        angles = [cfg["angL"], cfg["angR"]]
    else:
        angles = [r["angle"] for r in cfg.get("rows", [])]
    if any(not 0 <= a < 90 for a in angles):
        raise ValueError("Углы выходов должны быть от 0 до 90°")
    if t == "standard":
        D1 = cfg["D1"]
        D2 = cfg["D2"]
        mod1 = cfg.get("mod1", "")
        mod2 = cfg.get("mod2", "")
        ang2 = cfg["angle2"]
        side2 = cfg.get("side2", "L")
        if D1 <= 0 or D2 <= 0 or D1 >= D0 or D2 >= D0:
            raise ValueError("Проверьте D1, D2: они должны быть > 0 и < D0")
        z_top = 100.0 + Hc
        R1 = D1 / 2.0
        # Нижнее кольцо
        polys.append({"pts": rect(-D0 / 2, 0, D0 / 2, 100), "fill": "#fde9c8"})
        # Вертикальный конус
        polys.append({"pts": [[-D0 / 2, 100], [D0 / 2, 100], [R1, z_top], [-R1, z_top]], "fill": "#e8f1fb"})
        # Верхнее кольцо
        polys.append({"pts": rect(-R1, z_top, R1, z_top + 100), "fill": "#fde9c8"})
        # Наклонный выход
        if side2 == "L":
            P2 = [-R1, z_top]
        else:
            P2 = [R1, z_top]
        o2 = make_output_2d(D0, P2, D2, ang2, side2, True)
        polys.append({"pts": o2["cone"], "fill": "#fbe3c0"})
        polys.append({"pts": o2["ring"], "fill": "#fde9c8"})
        red_lines.append([P2, o2["Q"]])
        outputs_3d.append({"kind": "vertical", "z_top": z_top, "R": R1, "ring": True, "mod": mod1})
        outputs_3d.append({
            "kind": "angled",
            "Cx": o2["C"][0], "Cz": o2["C"][1],
            "R": o2["R"], "angle": ang2, "side": side2, "mod": mod2
        })
        d0_str = fmt_d(D0, "")
        d1_str = fmt_d(D1, mod1)
        d2_str = fmt_d(D2, mod2)
        blkname = f"Коллектор-{d0_str}х{d1_str}х{d2_str}-Х"
        title = blkname
        sub = f"Стандартный: D0={int(D0)}, Hc={int(Hc)}; прямой {d1_str}@0°, наклонный {d2_str}@{ang2}°"
        hc = {"x": -D0 / 2 - 110, "y1": 100, "y2": z_top, "label": f"Hc={int(Hc)}"}
        d0_lbl = f"D0={int(D0)}"
        lbls = [
            {"x": 0, "y": z_top + 50, "text": f"{d1_str}@0°"},
            {"x": (P2[0] + o2["W"][0]) / 2, "y": (P2[1] + o2["W"][1]) / 2 - 15,
             "text": f"{d2_str}@{ang2}°", "dx": -10 if side2 == "L" else 10},
        ]
    elif t == "y":
        DL = cfg["DL"]
        DR = cfg["DR"]
        modL = cfg.get("modL", "")
        modR = cfg.get("modR", "")
        angL = cfg["angL"]
        angR = cfg["angR"]
        if DL <= 0 or DR <= 0 or DL >= D0 or DR >= D0:
            raise ValueError("Проверьте диаметры выходов: > 0 и < D0")
        yN = 100.0 + Hc
        # Нижнее кольцо
        polys.append({"pts": rect(-D0 / 2, 0, D0 / 2, 100), "fill": "#fde9c8"})
        # Левый и правый выходы (offset60=False, привязка ±30 на yN)
        oL = make_output_2d(D0, [-30.0, yN], DL, angL, 'L', False)
        oR = make_output_2d(D0, [30.0, yN], DR, angR, 'R', False)
        polys.append({"pts": oL["cone"], "fill": "#fbe3c0"})
        polys.append({"pts": oL["ring"], "fill": "#fde9c8"})
        polys.append({"pts": oR["cone"], "fill": "#fbe3c0"})
        polys.append({"pts": oR["ring"], "fill": "#fde9c8"})
        # Отрезки по 30 мм от оси: только построение, тело по ним не строится
        red_lines.append([[-30.0, yN], [30.0, yN]])
        outputs_3d.append({
            "kind": "angled", "Cx": oL["C"][0], "Cz": oL["C"][1],
            "R": oL["R"], "angle": angL, "side": "L", "mod": modL
        })
        outputs_3d.append({
            "kind": "angled", "Cx": oR["C"][0], "Cz": oR["C"][1],
            "R": oR["R"], "angle": angR, "side": "R", "mod": modR
        })
        d0_str = fmt_d(D0, "")
        dl_str = fmt_d(DL, modL)
        dr_str = fmt_d(DR, modR)
        blkname = f"Коллектор-{d0_str}х{dl_str}х{dr_str}-Y"
        title = blkname
        sub = f"Y-образный: D0={int(D0)}, Hc={int(Hc)}; выходы {dl_str}@{angL}° и {dr_str}@{angR}°"
        hc = {"x": -D0 / 2 - 110, "y1": 100, "y2": yN, "label": f"Hc={int(Hc)}"}
        d0_lbl = f"D0={int(D0)}"
        lbls = [
            {"x": 0, "y": yN, "text": "60", "dy": -8},
            {"x": (-30 + oL["W"][0]) / 2, "y": (yN + oL["W"][1]) / 2,
             "text": f"{dl_str}@{angL}°", "dx": -10},
            {"x": (30 + oR["W"][0]) / 2, "y": (yN + oR["W"][1]) / 2,
             "text": f"{dr_str}@{angR}°", "dx": 10},
        ]
    elif t == "multi":
        N = int(cfg["N"])
        rows = cfg["rows"]  # список dict: D, mod, angle, side, idx
        # Проверка
        if not (3 <= N <= 7):
            raise ValueError("Количество выходов должно быть 3..7")
        for r in rows:
            if r["D"] <= 0 or r["D"] >= D0:
                raise ValueError("Каждый диаметр выхода должен быть > 0 и < D0")
        # Разделение на левую и правую цепочки
        odd = (N % 2 == 1)
        side_lbls = []
        def add_lbl(o, r):
            side_lbls.append({
                "x": (o["Q"][0] + o["W1"][0]) / 2, "y": (o["Q"][1] + o["W1"][1]) / 2,
                "text": f"{fmt_d(r['D'], r['mod'])}@{r['angle']:g}°",
            })
        if odd:
            m = N // 2
            Dc = rows[m]["D"]
            left_rows = [rows[i] for i in range(m - 1, -1, -1)]   # от центра наружу
            right_rows = [rows[i] for i in range(m + 1, N)]       # от центра наружу
            left_drop = sum((60.0 + r["D"]) * math.sin(math.radians(r["angle"])) for r in left_rows)
            right_drop = sum((60.0 + r["D"]) * math.sin(math.radians(r["angle"])) for r in right_rows)
            maxDrop = max(left_drop, right_drop)
            yC = 100.0 + Hc + maxDrop
            # Центральный вертикальный выход
            polys.append({"pts": rect(-D0 / 2, 0, D0 / 2, 100), "fill": "#fde9c8"})
            polys.append({"pts": [[-D0 / 2, 100], [D0 / 2, 100], [Dc / 2, yC], [-Dc / 2, yC]], "fill": "#e8f1fb"})
            polys.append({"pts": rect(-Dc / 2, yC, Dc / 2, yC + 100), "fill": "#fde9c8"})
            outputs_3d.append({"kind": "vertical", "z_top": yC, "R": Dc / 2, "ring": True, "mod": rows[m]["mod"]})
            # Левые и правые цепочки
            curP_L = [-Dc / 2, yC]
            for r in left_rows:
                o = make_output_2d(D0, curP_L, r["D"], r["angle"], 'L', True)
                polys.append({"pts": o["cone"], "fill": "#fbe3c0"})
                polys.append({"pts": o["ring"], "fill": "#fde9c8"})
                add_lbl(o, r)
                red_lines.append([curP_L, o["Q"]])
                outputs_3d.append({
                    "kind": "angled", "Cx": o["C"][0], "Cz": o["C"][1],
                    "R": o["R"], "angle": r["angle"], "side": "L", "mod": r["mod"]
                })
                curP_L = o["outerBottom"]
            curP_R = [Dc / 2, yC]
            for r in right_rows:
                o = make_output_2d(D0, curP_R, r["D"], r["angle"], 'R', True)
                polys.append({"pts": o["cone"], "fill": "#fbe3c0"})
                polys.append({"pts": o["ring"], "fill": "#fde9c8"})
                add_lbl(o, r)
                red_lines.append([curP_R, o["Q"]])
                outputs_3d.append({
                    "kind": "angled", "Cx": o["C"][0], "Cz": o["C"][1],
                    "R": o["R"], "angle": r["angle"], "side": "R", "mod": r["mod"]
                })
                curP_R = o["outerBottom"]
            # Номенклатура: D0, центральный (напротив), затем остальные слева направо
            order = [m] + [i for i in range(N) if i != m]
            parts = [fmt_d(D0, "")] + [fmt_d(rows[i]["D"], rows[i]["mod"]) for i in order]
            blkname = "Коллектор-" + "х".join(parts) + "-Х"
        else:
            m = N // 2
            # Центральная пара: индексы m-1 (L) и m (R), offset60=False, P=∓30 на yC
            cL = rows[m - 1]
            cR = rows[m]
            outer_left = [rows[i] for i in range(m - 2, -1, -1)]
            outer_right = [rows[i] for i in range(m + 1, N)]
            drop_CL = cL["D"] * math.sin(math.radians(cL["angle"]))
            drop_CR = cR["D"] * math.sin(math.radians(cR["angle"]))
            left_drop = drop_CL + sum((60.0 + r["D"]) * math.sin(math.radians(r["angle"])) for r in outer_left)
            right_drop = drop_CR + sum((60.0 + r["D"]) * math.sin(math.radians(r["angle"])) for r in outer_right)
            maxDrop = max(left_drop, right_drop)
            yC = 100.0 + Hc + maxDrop
            polys.append({"pts": rect(-D0 / 2, 0, D0 / 2, 100), "fill": "#fde9c8"})
            # Центральная левая
            oCL = make_output_2d(D0, [-30.0, yC], cL["D"], cL["angle"], 'L', False)
            polys.append({"pts": oCL["cone"], "fill": "#e8f1fb"})
            polys.append({"pts": oCL["ring"], "fill": "#fde9c8"})
            add_lbl(oCL, cL)
            outputs_3d.append({
                "kind": "angled", "Cx": oCL["C"][0], "Cz": oCL["C"][1],
                "R": oCL["R"], "angle": cL["angle"], "side": "L", "mod": cL["mod"]
            })
            # Центральная правая
            oCR = make_output_2d(D0, [30.0, yC], cR["D"], cR["angle"], 'R', False)
            polys.append({"pts": oCR["cone"], "fill": "#e8f1fb"})
            polys.append({"pts": oCR["ring"], "fill": "#fde9c8"})
            add_lbl(oCR, cR)
            outputs_3d.append({
                "kind": "angled", "Cx": oCR["C"][0], "Cz": oCR["C"][1],
                "R": oCR["R"], "angle": cR["angle"], "side": "R", "mod": cR["mod"]
            })
            red_lines.append([[-30.0, yC], [30.0, yC]])
            curP_L = oCL["outerBottom"]
            for r in outer_left:
                o = make_output_2d(D0, curP_L, r["D"], r["angle"], 'L', True)
                polys.append({"pts": o["cone"], "fill": "#fbe3c0"})
                polys.append({"pts": o["ring"], "fill": "#fde9c8"})
                add_lbl(o, r)
                red_lines.append([curP_L, o["Q"]])
                outputs_3d.append({
                    "kind": "angled", "Cx": o["C"][0], "Cz": o["C"][1],
                    "R": o["R"], "angle": r["angle"], "side": "L", "mod": r["mod"]
                })
                curP_L = o["outerBottom"]
            curP_R = oCR["outerBottom"]
            for r in outer_right:
                o = make_output_2d(D0, curP_R, r["D"], r["angle"], "R", True)
                polys.append({"pts": o["cone"], "fill": "#fbe3c0"})
                polys.append({"pts": o["ring"], "fill": "#fde9c8"})
                add_lbl(o, r)
                red_lines.append([curP_R, o["Q"]])
                outputs_3d.append({
                    "kind": "angled", "Cx": o["C"][0], "Cz": o["C"][1],
                    "R": o["R"], "angle": r["angle"], "side": "R", "mod": r["mod"]
                })
                curP_R = o["outerBottom"]
            # Номенклатура: слева направо
            parts = [fmt_d(D0, "")] + [fmt_d(r["D"], r["mod"]) for r in rows]
            blkname = "Коллектор-" + "х".join(parts) + "-Х"
        title = blkname
        sub = f"Многоканальный: {N} вых., D0={int(D0)}, Hc={int(Hc)}"
        hc = {"x": -D0 / 2 - 110, "y1": 100, "y2": 100.0 + Hc, "label": f"Hc={int(Hc)}"}
        d0_lbl = f"D0={int(D0)}"
        # Подписи подписываем для каждой позиции
        lbls = []
        if odd:
            lbls.append({"x": 0, "y": yC + 50, "text": f"{fmt_d(Dc, rows[m]['mod'])}@0°"})
        lbls.extend(side_lbls)
    else:
        raise ValueError("Неизвестный тип коллектора")
    # Отводы. Для прямого выхода с (от): в сторону, противоположную D2,
    # в многоканальном — вправо.
    center_side = "R"
    if t == "standard" and cfg.get("side2", "L") == "R":
        center_side = "L"
    bends = [b for b in (make_bend(o, center_side) for o in outputs_3d) if b]
    for b in bends:
        polys.extend(bend_polys(b))
    if "d0_lbl" not in locals():
        d0_lbl = f"D0={int(D0)}"
    if "lbls" not in locals():
        lbls = []
    return {
        "polys": polys,
        "red_lines": red_lines,
        "hc": hc,
        "d0_lbl": d0_lbl,
        "labels": lbls,
        "title": title,
        "sub": sub,
        "blkname": blkname,
        "outputs_3d": outputs_3d,
        "bends": bends,
        "D0": D0,
        "Hc": Hc,
    }

# ============================================================
# 3. ГЕНЕРАЦИЯ AUTOLISP
# ============================================================
def build_lisp(cfg, geom, dwg_path, dxf_path):
    blkname = geom["blkname"]
    D0 = geom["D0"]
    R0 = D0 / 2.0
    dwg_l = dwg_path.replace("\\", "/").replace('"', '\\"')
    dxf_l = dxf_path.replace("\\", "/").replace('"', '\\"')
    blk_l = blkname.replace('"', '\\"')
    lines = []
    A = lines.append
    # Сечение: замкнутая полилиния из двух дуг с началом на оси X текущей ПСК.
    # У CIRCLE в наклонной плоскости начальная точка повёрнута на 90°
    # относительно нижнего круга, из-за чего LOFT может закручиваться.
    A("(defun col:section (R z)")
    A('  (command "_.PLINE" "_non" (list R 0.0 z) "_A"')
    A('           "_CE" "_non" (list 0.0 0.0 z) "_non" (list (- R) 0.0 z) "_CL")')
    A("  (entlast)")
    A(")")
    A("")
    A("(defun c:BUILDCOL ( / R0 cb1 cb2 e1 e2 mark ent ss_all ss_blk blkname dwgpath dxfpath)")
    A("")
    A(f"  (setq R0 {R0:.4f})")
    A('  (setvar "CMDECHO" 0)')
    A('  (setvar "OSMODE" 0)')
    A('  (setvar "FILEDIA" 0)')
    A('  (setvar "DELOBJ" 1)')
    A('  (setvar "PLINEWID" 0.0)')
    A('  (setvar "LOFTNORMALS" 0)')
    A('  (setvar "INSUNITS" 4)')
    A('  (command "_.UCS" "_W")')
    A("")
    A("  ;; Метка: всё, что создано после неё, войдёт в блок")
    A('  (entmake (list (cons 0 "POINT") (list 10 0.0 0.0 0.0)))')
    A("  (setq mark (entlast))")
    A("")
    A("  ;; --- Нижнее кольцо D0, высота 100 ---")
    A("  (setq cb1 (col:section R0 0.0))")
    A('  (command "_.EXTRUDE" cb1 "" 100.0)')
    A("")
    for idx, out in enumerate(geom["outputs_3d"], start=1):
        A(f"  ;; --- Выход {idx} ---")
        R = out["R"]
        if out["kind"] == "vertical":
            z_top = out["z_top"]
            A("  (setq cb1 (col:section R0 100.0))")
            A(f"  (setq cb2 (col:section {R:.4f} {z_top:.4f}))")
            A('  (command "_.LOFT" cb1 cb2 "" "")')
            if out.get("ring", True):
                A(f"  (setq cb1 (col:section {R:.4f} {z_top:.4f}))")
                A('  (command "_.EXTRUDE" cb1 "" 100.0)')
        else:
            Cx = out["Cx"]
            Cz = out["Cz"]
            ang = out["angle"]
            ucs_y = -ang if out["side"] == "L" else ang
            A("  (setq cb1 (col:section R0 100.0))")
            A(f'  (command "_.UCS" "_non" (list {Cx:.4f} 0.0 {Cz:.4f}) "")')
            A(f'  (command "_.UCS" "_Y" {ucs_y:.4f})')
            A(f"  (setq cb2 (col:section {R:.4f} 0.0))")
            A('  (command "_.LOFT" cb1 cb2 "" "")')
            A(f"  (setq cb1 (col:section {R:.4f} 0.0))")
            A('  (command "_.EXTRUDE" cb1 "" 100.0)')
            A('  (command "_.UCS" "_W")')
        A("")
    A("  ;; Сбор созданных тел")
    A("  (setq ss_all (ssadd) ent mark)")
    A('  (while (setq ent (entnext ent))')
    A('    (if (= (cdr (assoc 0 (entget ent))) "3DSOLID") (ssadd ent ss_all))')
    A("  )")
    A("")
    A("  ;; Объединение всех тел")
    A('  (command "_.UNION" ss_all "")')
    # Отводы и жёлтые кольца — отдельные тела, с коллектором не объединяются
    for i, bend in enumerate(geom["bends"], start=1):
        R = bend["D"] / 2.0
        turn = bend["turn"]
        axis = turn * bend["Rb"]
        A(f"  ;; --- Отвод {i}: Ø{bend['D']:g}, R{bend['Rb']:g}, {bend['sweep']:g}° ---")
        A(f'  (command "_.UCS" "_non" (list {bend["E"][0]:.4f} 0.0 {bend["E"][1]:.4f}) "")')
        A(f'  (command "_.UCS" "_Y" {bend["rot"]:.4f})')
        A(f"  (setq cb1 (col:section {R + COLLAR_T:.4f} {-COLLAR_H:.4f}))")
        A(f'  (command "_.EXTRUDE" cb1 "" {COLLAR_H:.1f})')
        A("  (setq e1 (entlast))")
        A(f"  (setq cb1 (col:section {R:.4f} {-COLLAR_H:.4f}))")
        A(f'  (command "_.EXTRUDE" cb1 "" {COLLAR_H:.1f})')
        A("  (setq e2 (entlast))")
        A('  (command "_.SUBTRACT" e1 "" e2 "")')
        A('  (command "_.CHPROP" e1 "" "_C" 2 "")')
        A(f"  (setq cb1 (col:section {R:.4f} 0.0))")
        A(f'  (command "_.REVOLVE" cb1 "" "_non" (list {axis:.4f} 0.0 0.0) "_non" (list {axis:.4f} {turn:.1f} 0.0) {bend["sweep"]:.4f})')
        A('  (command "_.UCS" "_W")')
        A("")
    A("  ;; Все тела в блок, метку удаляем")
    A("  (setq ss_blk (ssadd) ent mark)")
    A('  (while (setq ent (entnext ent))')
    A('    (if (= (cdr (assoc 0 (entget ent))) "3DSOLID") (ssadd ent ss_blk))')
    A("  )")
    A("  (entdel mark)")
    A("")
    A("  ;; Создание блока с именем номенклатуры")
    A(f'  (setq blkname "{blk_l}")')
    A('  (if (tblsearch "BLOCK" blkname)')
    A('    (command "_.-BLOCK" blkname "_Y" (list 0.0 0.0 0.0) ss_blk "")')
    A('    (command "_.-BLOCK" blkname (list 0.0 0.0 0.0) ss_blk "")')
    A("  )")
    A('  (command "_.-INSERT" blkname (list 0.0 0.0 0.0) 1 1 0)')
    A("")
    A("  ;; Изометрия и концептуальный вид")
    A('  (command "_.VPOINT" (list 1.0 -1.0 1.0))')
    A('  (command "_.ZOOM" "_E")')
    A('  (command "_.VSCURRENT" "_C")')
    A("")
    A("  ;; Сохранение")
    A(f'  (setq dwgpath "{dwg_l}")')
    A(f'  (setq dxfpath "{dxf_l}")')
    # Иначе AutoCAD спросит о замене и собьёт последовательность команд
    A('  (if (findfile dwgpath) (vl-file-delete dwgpath))')
    A('  (if (findfile dxfpath) (vl-file-delete dxfpath))')
    A('  (command "_.SAVEAS" "_2018" dwgpath)')
    A('  (command "_.DXFOUT" dxfpath "")')
    A("")
    A('  (setvar "FILEDIA" 1)')
    A('  (setvar "CMDECHO" 1)')
    A("")
    A('  (princ (strcat "\\nГотово. Блок: " blkname))')
    A("  (princ)")
    A(")")
    A("")
    A('(princ "\\nЗагружено. Введите BUILDCOL в командной строке AutoCAD.")')
    A("(princ)")
    A("")
    return "\n".join(lines)

# ============================================================
# 4. ГРАФИЧЕСКИЙ ИНТЕРФЕЙС
# ============================================================
DEFAULT_ANGLES = {
    3: [30, 0, 30],
    4: [30, 5, 5, 30],
    5: [30, 15, 0, 15, 30],
    6: [30, 15, 5, 5, 15, 30],
    7: [45, 30, 15, 0, 15, 30, 45],
}

class CollectorApp:
    def __init__(self, root):
        self.root = root
        root.title("Генератор коллекторов — 3D")
        root.geometry("1120x780")
        main = ttk.Frame(root, padding=10)
        main.pack(fill="both", expand=True)
        left = ttk.LabelFrame(main, text="Параметры", padding=10)
        left.pack(side="left", fill="y", padx=(0, 10))
        # Тип коллектора
        ttk.Label(left, text="Тип коллектора:").pack(anchor="w")
        self.type_var = tk.StringVar(value="Стандартный (2)")
        self.type_cb = ttk.Combobox(
            left, textvariable=self.type_var, state="readonly", width=30,
            values=[
                "Стандартный (2: прямой + наклонный)",
                "Y-образный (2)",
                "Многоканальный (3–7)",
            ],
        )
        self.type_cb.pack(fill="x", pady=(2, 8))
        self.type_cb.bind("<<ComboboxSelected>>", lambda e: self.on_type_change())
        # D0
        ttk.Label(left, text="D0 — основной диаметр:").pack(anchor="w")
        self.d0_var = tk.StringVar(value="0")
        ttk.Entry(left, textvariable=self.d0_var, width=30).pack(fill="x", pady=(2, 8))
        self.d0_var.trace_add("write", lambda *a: self.update_preview())
        # Динамическая область
        self.dyn_frame = ttk.Frame(left)
        self.dyn_frame.pack(fill="x", pady=4)
        # Путь сохранения
        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)
        ttk.Label(left, text="Куда сохранить (DWG/DXF):").pack(anchor="w")
        self.path_var = tk.StringVar(value="")
        ttk.Entry(left, textvariable=self.path_var, width=30).pack(fill="x", pady=2)
        ttk.Button(left, text="Выбрать место...", command=self.choose_path).pack(fill="x", pady=2)
        ttk.Separator(left, orient="horizontal").pack(fill="x", pady=8)
        ttk.Button(left, text="Создать LISP-скрипт", command=self.create).pack(fill="x", pady=3)
        ttk.Button(left, text="Создать и запустить в AutoCAD", command=self.create_and_run).pack(fill="x", pady=3)
        self.status_var = tk.StringVar(value="Введите диаметры.")
        ttk.Label(left, textvariable=self.status_var, wraplength=260, foreground="#333").pack(anchor="w", pady=(10, 0))
        # Правая часть — превью
        right = ttk.LabelFrame(main, text="2D-превью", padding=10)
        right.pack(side="left", fill="both", expand=True)
        self.canvas = tk.Canvas(right, bg="white", width=720, height=680)
        self.canvas.pack(fill="both", expand=True)
        # Переменные динамических полей
        self.std_vars = {}
        self.y_vars = {}
        self.multi_N_var = tk.StringVar(value="3")
        self.multi_rows_vars = []
        self.on_type_change()

    def on_type_change(self):
        for w in self.dyn_frame.winfo_children():
            w.destroy()
        self.std_vars = {}
        self.y_vars = {}
        self.multi_rows_vars = []
        t = self.type_var.get()
        if t.startswith("Стандартный"):
            self.build_standard_ui()
        elif t.startswith("Y"):
            self.build_y_ui()
        else:
            self.build_multi_ui()
        self.update_preview()

    def build_standard_ui(self):
        f = self.dyn_frame
        self.std_vars = {
            "d1": tk.StringVar(value="0"),
            "mod1": tk.StringVar(value=""),
            "d2": tk.StringVar(value="0"),
            "mod2": tk.StringVar(value=""),
            "angle2": tk.StringVar(value="30"),
            "side2": tk.StringVar(value="Левый"),
        }
        ttk.Label(f, text="D1 — прямой выход (напротив):").pack(anchor="w")
        ttk.Entry(f, textvariable=self.std_vars["d1"], width=30).pack(fill="x")
        ttk.Combobox(f, textvariable=self.std_vars["mod1"], values=["", "(г)", "(от)", "(отвн)"], width=28).pack(fill="x", pady=(2, 6))
        ttk.Label(f, text="D2 — наклонный выход:").pack(anchor="w")
        ttk.Entry(f, textvariable=self.std_vars["d2"], width=30).pack(fill="x")
        ttk.Combobox(f, textvariable=self.std_vars["mod2"], values=["", "(г)", "(от)", "(отвн)"], width=28).pack(fill="x", pady=(2, 6))
        ttk.Label(f, text="Угол наклона D2, °:").pack(anchor="w")
        ttk.Entry(f, textvariable=self.std_vars["angle2"], width=10).pack(anchor="w", pady=(2, 6))
        ttk.Label(f, text="Сторона D2:").pack(anchor="w")
        ttk.Combobox(f, textvariable=self.std_vars["side2"], values=["Левый", "Правый"], state="readonly", width=12).pack(anchor="w", pady=(2, 6))
        for v in self.std_vars.values():
            v.trace_add("write", lambda *a: self.update_preview())

    def build_y_ui(self):
        f = self.dyn_frame
        self.y_vars = {
            "dl": tk.StringVar(value="0"),
            "modl": tk.StringVar(value=""),
            "dr": tk.StringVar(value="0"),
            "modr": tk.StringVar(value=""),
            "ang_l": tk.StringVar(value="30"),
            "ang_r": tk.StringVar(value="30"),
        }
        ttk.Label(f, text="Левый выход Dл:").pack(anchor="w")
        ttk.Entry(f, textvariable=self.y_vars["dl"], width=30).pack(fill="x")
        ttk.Combobox(f, textvariable=self.y_vars["modl"], values=["", "(г)", "(от)", "(отвн)"], width=28).pack(fill="x", pady=(2, 6))
        ttk.Label(f, text="Правый выход Dп:").pack(anchor="w")
        ttk.Entry(f, textvariable=self.y_vars["dr"], width=30).pack(fill="x")
        ttk.Combobox(f, textvariable=self.y_vars["modr"], values=["", "(г)", "(от)", "(отвн)"], width=28).pack(fill="x", pady=(2, 6))
        ttk.Label(f, text="Угол левого, °:").pack(anchor="w")
        ttk.Entry(f, textvariable=self.y_vars["ang_l"], width=10).pack(anchor="w", pady=(2, 6))
        ttk.Label(f, text="Угол правого, °:").pack(anchor="w")
        ttk.Entry(f, textvariable=self.y_vars["ang_r"], width=10).pack(anchor="w", pady=(2, 6))
        for v in self.y_vars.values():
            v.trace_add("write", lambda *a: self.update_preview())

    def build_multi_ui(self):
        f = self.dyn_frame
        top = ttk.Frame(f)
        top.pack(fill="x", pady=(0, 6))
        ttk.Label(top, text="Число выходов (3–7):").pack(side="left")
        n_cb = ttk.Combobox(top, textvariable=self.multi_N_var, state="readonly", width=5,
                            values=["3", "4", "5", "6", "7"])
        n_cb.pack(side="left", padx=6)
        n_cb.bind("<<ComboboxSelected>>", lambda e: self.populate_multi_rows())
        self.multi_rows_frame = ttk.Frame(f)
        self.multi_rows_frame.pack(fill="x")
        self.populate_multi_rows()

    def populate_multi_rows(self):
        for w in self.multi_rows_frame.winfo_children():
            w.destroy()
        self.multi_rows_vars = []
        N = int(self.multi_N_var.get())
        angles = DEFAULT_ANGLES.get(N, [30] * N)
        # Заголовки таблицы
        ttk.Label(self.multi_rows_frame, text="Поз.").grid(row=0, column=0, sticky="w", padx=2)
        ttk.Label(self.multi_rows_frame, text="D").grid(row=0, column=1, sticky="w", padx=2)
        ttk.Label(self.multi_rows_frame, text="Угол°").grid(row=0, column=2, sticky="w", padx=2)
        ttk.Label(self.multi_rows_frame, text="Прим.").grid(row=0, column=3, sticky="w", padx=2)
        odd = (N % 2 == 1)
        m = N // 2
        for i in range(N):
            if odd and i == m:
                pos_name = "Центр(0°)"
            elif i == 0:
                pos_name = "Лев.край"
            elif i == N - 1:
                pos_name = "Прав.край"
            elif odd and i < m:
                pos_name = f"Лев.{m-i}"
            elif odd and i > m:
                pos_name = f"Прав.{i-m}"
            else:
                if i == m - 1:
                    pos_name = "Ц.лев"
                elif i == m:
                    pos_name = "Ц.прав"
                elif i < m - 1:
                    pos_name = f"Лев.{m-1-i}"
                else:
                    pos_name = f"Прав.{i-m+1}"
            v_d = tk.StringVar(value="0")
            v_ang = tk.StringVar(value=str(angles[i]))
            v_mod = tk.StringVar(value="")
            row = i + 1
            ttk.Label(self.multi_rows_frame, text=pos_name, width=9).grid(row=row, column=0, sticky="w", padx=2, pady=1)
            ttk.Entry(self.multi_rows_frame, textvariable=v_d, width=7).grid(row=row, column=1, padx=2, pady=1)
            ent_ang = ttk.Entry(self.multi_rows_frame, textvariable=v_ang, width=5)
            ent_ang.grid(row=row, column=2, padx=2, pady=1)
            ttk.Combobox(self.multi_rows_frame, textvariable=v_mod, values=["", "(г)", "(от)", "(отвн)"], width=7).grid(row=row, column=3, padx=2, pady=1)
            if odd and i == m:
                v_ang.set("0")
                ent_ang.configure(state="disabled")
            self.multi_rows_vars.append({"D": v_d, "angle": v_ang, "mod": v_mod, "idx": i})
            v_d.trace_add("write", lambda *a: self.update_preview())
            v_ang.trace_add("write", lambda *a: self.update_preview())
            v_mod.trace_add("write", lambda *a: self.update_preview())

    def choose_path(self):
        p = filedialog.asksaveasfilename(
            title="Куда сохранить DWG",
            defaultextension=".dwg",
            filetypes=[("AutoCAD DWG", "*.dwg")],
            initialdir=os.path.dirname(os.path.abspath(__file__)),
        )
        if p:
            self.path_var.set(p)

    def parse_inputs(self):
        try:
            D0 = float(self.d0_var.get().replace(",", "."))
        except ValueError:
            return None
        if D0 < 100:
            return None
        t = self.type_var.get()
        if t.startswith("Стандартный"):
            try:
                D1 = float(self.std_vars["d1"].get().replace(",", "."))
                D2 = float(self.std_vars["d2"].get().replace(",", "."))
                ang = float(self.std_vars["angle2"].get().replace(",", "."))
            except ValueError:
                return None
            side2 = "L" if self.std_vars["side2"].get() == "Левый" else "R"
            if D1 <= 0 or D2 <= 0 or D1 >= D0 or D2 >= D0:
                return None
            return {
                "type": "standard",
                "D0": D0,
                "D1": D1, "D2": D2,
                "mod1": self.std_vars["mod1"].get(),
                "mod2": self.std_vars["mod2"].get(),
                "angle2": ang,
                "side2": side2,
            }
        elif t.startswith("Y"):
            try:
                DL = float(self.y_vars["dl"].get().replace(",", "."))
                DR = float(self.y_vars["dr"].get().replace(",", "."))
                angL = float(self.y_vars["ang_l"].get().replace(",", "."))
                angR = float(self.y_vars["ang_r"].get().replace(",", "."))
            except ValueError:
                return None
            if DL <= 0 or DR <= 0 or DL >= D0 or DR >= D0:
                return None
            return {
                "type": "y",
                "D0": D0,
                "DL": DL, "DR": DR,
                "modL": self.y_vars["modl"].get(),
                "modR": self.y_vars["modr"].get(),
                "angL": angL, "angR": angR,
            }
        else:
            N = int(self.multi_N_var.get())
            rows = []
            for i, rv in enumerate(self.multi_rows_vars):
                try:
                    D = float(rv["D"].get().replace(",", "."))
                    ang = float(rv["angle"].get().replace(",", "."))
                except ValueError:
                    return None
                if D <= 0 or D >= D0:
                    return None
                if N % 2 == 1 and i == N // 2:
                    ang = 0.0
                rows.append({
                    "D": D, "angle": ang, "mod": rv["mod"].get(), "idx": i
                })
            return {"type": "multi", "D0": D0, "N": N, "rows": rows}

    def update_preview(self):
        self.canvas.delete("all")
        cfg = self.parse_inputs()
        if not cfg:
            self.canvas.create_text(360, 340, text="Введите корректные диаметры (>0, выходы < D0, D0 ≥ 100)",
                                    font=("Arial", 13), fill="#999")
            self.status_var.set("Ожидание корректных данных.")
            return
        try:
            geom = compute_geometry(cfg)
        except Exception as e:
            self.canvas.create_text(360, 340, text=f"Ошибка: {e}", font=("Arial", 12), fill="#c33")
            self.status_var.set(str(e))
            return
        polys = geom["polys"]
        red_lines = geom["red_lines"]
        hc = geom["hc"]
        minX = min(p[0] for poly in polys for p in poly["pts"])
        maxX = max(p[0] for poly in polys for p in poly["pts"])
        minY = min(p[1] for poly in polys for p in poly["pts"])
        maxY = max(p[1] for poly in polys for p in poly["pts"])
        minX = min(minX, hc["x"] - 20)
        W_canvas, H_canvas = 720, 680
        pad_l, pad_r, pad_t, pad_b = 50, 30, 45, 45
        s = min((W_canvas - pad_l - pad_r) / max(1, maxX - minX),
                (H_canvas - pad_t - pad_b) / max(1, maxY - minY))
        tx = W_canvas / 2 - (minX + maxX) / 2 * s
        ty = H_canvas - pad_b + minY * s
        def S(pt):
            return (tx + pt[0] * s, ty - pt[1] * s)
        # Ось
        self.canvas.create_line(*S((0, -40)), *S((0, maxY + 40)), fill="#8a96a3", dash=(6, 4))
        # Полигоны
        for poly in polys:
            flat = [c for p in poly["pts"] for c in S(p)]
            self.canvas.create_polygon(flat, fill=poly["fill"], outline="#1f3a5f", width=2)
        # Красные 60
        for a, b in red_lines:
            self.canvas.create_line(*S(a), *S(b), fill="#d40000", width=2)
        # D0 размер
        d0half = geom["D0"] / 2
        x1, y = S((-d0half, -30))
        x2, _ = S((d0half, -30))
        self.canvas.create_line(x1, y, x2, y, fill="#d40000", width=1)
        for xx in (-d0half, d0half):
            sx, sy = S((xx, -30))
            self.canvas.create_line(sx, sy - 4, sx, sy + 4, fill="#d40000", width=1)
        self.canvas.create_text((x1 + x2) / 2, y + 16, text=geom["d0_lbl"],
                                fill="#d40000", font=("Arial", 11, "bold"))
        # Hc
        sx1, sy1 = S((hc["x"], hc["y1"]))
        sx2, sy2 = S((hc["x"], hc["y2"]))
        self.canvas.create_line(sx1, sy1, sx2, sy2, fill="#d40000", width=1)
        for sy in (sy1, sy2):
            self.canvas.create_line(sx1 - 5, sy, sx1 + 5, sy, fill="#d40000", width=1)
        mx, my = sx1 - 10, (sy1 + sy2) / 2
        self.canvas.create_text(mx, my, text=hc["label"], fill="#d40000", angle=90,
                                font=("Arial", 11, "bold"))
        # Подписи
        for lb in geom["labels"]:
            lx, ly = S((lb["x"], lb["y"]))
            self.canvas.create_text(lx + lb.get("dx", 0), ly + lb.get("dy", 0), text=lb["text"],
                                    fill="#c00000", font=("Arial", 10, "bold"))
        # Заголовок
        self.canvas.create_text(W_canvas / 2, 18, text=geom["title"],
                                font=("Arial", 12, "bold"))
        self.canvas.create_text(W_canvas / 2, 36, text=geom["sub"],
                                font=("Arial", 9), fill="#555")
        self.status_var.set(f"{geom['blkname']} | Hc={int(geom['Hc'])}")

    def create_lisp_file(self):
        cfg = self.parse_inputs()
        if not cfg:
            messagebox.showerror("Ошибка", "Введите корректные диаметры:\n• D0 ≥ 100\n• все выходы > 0 и < D0")
            return None
        try:
            compute_geometry(cfg)
        except ValueError as e:
            messagebox.showerror("Ошибка", str(e))
            return None
        dwg_path = self.path_var.get().strip()
        if not dwg_path:
            geom_tmp = compute_geometry(cfg)
            dwg_path = filedialog.asksaveasfilename(
                title="Куда сохранить DWG",
                defaultextension=".dwg",
                filetypes=[("AutoCAD DWG", "*.dwg")],
                initialdir=os.path.dirname(os.path.abspath(__file__)),
                initialfile=f"{geom_tmp['blkname']}.dwg",
            )
            if not dwg_path:
                return None
            self.path_var.set(dwg_path)
        # Если имя было предложено программой, обновляем его под текущие параметры
        if os.path.basename(dwg_path).startswith("Коллектор-"):
            name = compute_geometry(cfg)["blkname"] + ".dwg"
            dwg_path = os.path.join(os.path.dirname(dwg_path), name)
            self.path_var.set(dwg_path)
        base, _ = os.path.splitext(dwg_path)
        dxf_path = base + ".dxf"
        lisp_path = base + ".lsp"
        geom = compute_geometry(cfg)
        lisp_code = build_lisp(cfg, geom, dwg_path, dxf_path)
        with open(lisp_path, "w", encoding="utf-8") as f:
            f.write(lisp_code)
        self.status_var.set(f"LISP создан: {lisp_path}")
        return lisp_path, dwg_path, dxf_path, geom["blkname"]

    def create(self):
        res = self.create_lisp_file()
        if not res:
            return
        lisp_path, dwg_path, dxf_path, blkname = res
        messagebox.showinfo(
            "Готово",
            f"LISP-скрипт сохранён:\n{lisp_path}\n\n"
            f"В AutoCAD:\n"
            f"1. APPLOAD → загрузите .lsp (или перетащите в окно).\n"
            f"2. Введите BUILDCOL.\n\n"
            f"Будет создан блок: {blkname}\n"
            f"DWG: {dwg_path}\nDXF: {dxf_path}"
        )

    def create_and_run(self):
        res = self.create_lisp_file()
        if not res:
            return
        lisp_path, dwg_path, dxf_path, blkname = res
        try:
            import win32com.client
        except ImportError:
            messagebox.showwarning(
                "pywin32 не установлен",
                "Для автозапуска установите: py -m pip install pywin32\n\n"
                f"Или загрузите вручную:\n{lisp_path}"
            )
            return
        try:
            acad = win32com.client.Dispatch("AutoCAD.Application")
            acad.Visible = True
            doc = acad.Documents.Add()
            lp = lisp_path.replace("\\", "/")
            doc.SendCommand(f'(load "{lp}")\n')
            doc.SendCommand("BUILDCOL\n")
            self.status_var.set("Команда отправлена в AutoCAD.")
        except Exception as e:
            messagebox.showerror("Ошибка запуска AutoCAD", str(e))

if __name__ == "__main__":
    root = tk.Tk()
    app = CollectorApp(root)
    root.mainloop()
