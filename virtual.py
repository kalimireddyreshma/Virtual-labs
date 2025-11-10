import tkinter as tk
from tkinter import messagebox
import json, os, math

# ---------------------------
# Local Storage
# ---------------------------
USERS_FILE = "users.json"

def load_users():
    if os.path.exists(USERS_FILE):
        with open(USERS_FILE, "r") as f:
            return json.load(f)
    return {}

def save_users(users):
    with open(USERS_FILE, "w") as f:
        json.dump(users, f, indent=4)

users = load_users()
role = None
username = None

# ---------------------------
# Experiment Data + Calculator Specs
# Each experiment defines:
#  - title, desc, formula, tools
#  - inputs: list of (key, label)
#  - calc: function(inputs_dict) -> string (result message)
# ---------------------------
def calc_ohm(inputs):
    V = inputs.get("V")
    I = inputs.get("I")
    R = inputs.get("R")
    if V is None and I is not None and R is not None:
        return f"V = I × R = {I * R:.4f} V"
    if I is None and V is not None and R is not None:
        return f"I = V / R = {V / R:.4f} A"
    if R is None and V is not None and I is not None:
        return f"R = V / I = {V / I:.4f} Ω"
    return "Enter any two values (V, I, R) to compute the third."

def calc_power(inputs):
    P = inputs.get("P")
    V = inputs.get("V")
    I = inputs.get("I")
    cosphi = inputs.get("cosφ")
    # P = V * I * cosφ
    if P is None and V is not None and I is not None and cosphi is not None:
        return f"P = V×I×cosφ = {V * I * cosphi:.4f} W"
    if V is None and P is not None and I is not None and cosphi is not None and I*cosphi != 0:
        return f"V = P / (I×cosφ) = {P / (I * cosphi):.4f} V"
    if I is None and P is not None and V is not None and cosphi is not None and V*cosphi != 0:
        return f"I = P / (V×cosφ) = {P / (V * cosphi):.4f} A"
    if cosphi is None and P is not None and V is not None and I is not None and V*I != 0:
        return f"cosφ = P / (V×I) = {P / (V * I):.4f}"
    return "Provide three of P, V, I, cosφ to compute the missing one."

def calc_kvl_kcl(inputs):
    # For simplicity: user inputs comma separated voltages or currents to check sums = 0
    voltages = inputs.get("voltages")
    currents = inputs.get("currents")
    msg = []
    if voltages is not None:
        s = sum(voltages)
        msg.append(f"Sum of loop voltages = {s:.4f} (KVL expects ≈ 0)")
    if currents is not None:
        s = sum(currents)
        msg.append(f"Sum of node currents = {s:.4f} (KCL expects ≈ 0)")
    if not msg:
        return "Enter voltages (V1,V2,...) or currents (I1,I2,...) to check sums."
    return " | ".join(msg)

def calc_rlc(inputs):
    R = inputs.get("R")
    XL = inputs.get("XL")
    XC = inputs.get("XC")
    if R is None or XL is None or XC is None:
        return "Provide R, X_L and X_C to compute impedance Z."
    Z = math.sqrt(R*R + (XL - XC)**2)
    return f"Impedance Z = √(R² + (X_L - X_C)²) = {Z:.4f} Ω"

def calc_wheatstone(inputs):
    R1 = inputs.get("R1")
    R2 = inputs.get("R2")
    R3 = inputs.get("R3")
    if None in (R1,R2,R3):
        return "Provide R1, R2, R3 to compute unknown Rx using R1/R2 = R3/Rx."
    Rx = (R3 * R2) / R1
    return f"Rx = (R3×R2)/R1 = {Rx:.4f} Ω"

def calc_maxwell(inputs):
    R2 = inputs.get("R2")
    R3 = inputs.get("R3")
    C4 = inputs.get("C4")
    if None in (R2,R3,C4):
        return "Provide R2, R3, C4 to compute Lx = R2 × R3 × C4."
    Lx = R2 * R3 * C4
    return f"Lx = R2×R3×C4 = {Lx:.6e} H"

def calc_eff_motor(inputs):
    output = inputs.get("Output")
    input_p = inputs.get("Input")
    if output is None or input_p is None or input_p == 0:
        return "Provide Output and Input power (Input ≠ 0)."
    eff = (output / input_p) * 100.0
    return f"Efficiency = (Output / Input) × 100 = {eff:.2f} %"

def calc_transformer(inputs):
    V2 = inputs.get("V2")
    I2 = inputs.get("I2")
    cosphi = inputs.get("cosφ")
    Pcore = inputs.get("Pcore")
    Pcu = inputs.get("Pcu")
    if None in (V2,I2,cosphi,Pcore,Pcu):
        return "Provide V2, I2, cosφ, Pcore, Pcu to compute efficiency."
    numerator = V2 * I2 * cosphi
    denom = numerator + Pcore + Pcu
    if denom == 0:
        return "Denominator zero, invalid values."
    eff = (numerator / denom) * 100.0
    return f"Efficiency = {eff:.2f} %"

def calc_energy(inputs):
    N = inputs.get("N")
    K = inputs.get("K")
    if None in (N,K):
        return "Provide N (revolutions) and K (meter constant)."
    energy = (N * K) / 3600.0
    return f"Energy = (N×K)/3600 = {energy:.6f} kWh"

def calc_rectifier_half(inputs):
    Vm = inputs.get("Vm")
    if Vm is None:
        return "Provide Vm (peak voltage)."
    Vdc = Vm / math.pi
    return f"Vdc = Vm/π = {Vdc:.4f} V"

def calc_rectifier_full(inputs):
    Vm = inputs.get("Vm")
    if Vm is None:
        return "Provide Vm (peak voltage)."
    Vdc = 2 * Vm / math.pi
    return f"Vdc = 2Vm/π = {Vdc:.4f} V"

def calc_transistor(inputs):
    dIc = inputs.get("dIc")
    dIb = inputs.get("dIb")
    if None in (dIc,dIb) or dIb == 0:
        return "Provide ΔIc and ΔIb (ΔIb ≠ 0)."
    beta = dIc / dIb
    return f"β = ΔIc/ΔIb = {beta:.4f}"

def calc_capacitance(inputs):
    Q = inputs.get("Q")
    V = inputs.get("V")
    if None in (Q,V) or V == 0:
        return "Provide Q and V (V ≠ 0)."
    C = Q / V
    return f"C = Q/V = {C:.6e} F"

def calc_thevenin(inputs):
    Vth = inputs.get("Vth")
    Rth = inputs.get("Rth")
    RL = inputs.get("RL")
    if None in (Vth,Rth,RL):
        return "Provide Vth, Rth, RL to compute I_L."
    IL = Vth / (Rth + RL) if (Rth + RL) != 0 else None
    if IL is None:
        return "Invalid resistances (denominator zero)."
    return f"I_L = Vth / (Rth + RL) = {IL:.4f} A"

def calc_norton(inputs):
    IN = inputs.get("IN")
    RN = inputs.get("RN")
    RL = inputs.get("RL")
    if None in (IN,RN,RL):
        return "Provide IN, RN, RL to compute I_L."
    IL = IN * (RN / (RN + RL)) if (RN + RL) != 0 else None
    if IL is None:
        return "Invalid resistances (denominator zero)."
    return f"I_L = IN × (RN / (RN + RL)) = {IL:.4f} A"

# List of experiments: define inputs and calc function for each
experiments = [
    {
        "title": "Verification of Ohm’s Law",
        "desc": "To verify Ohm’s Law by plotting voltage vs current and determining resistance.",
        "formula": "V = I × R",
        "tools": "Ammeter, Voltmeter, Variable Resistor, DC Supply",
        "inputs": [("V","Voltage V (V)"), ("I","Current I (A)"), ("R","Resistance R (Ω)")],
        "calc": calc_ohm
    },
    {
        "title": "Measurement of Power and Power Factor in AC Circuits",
        "desc": "To measure power and power factor in AC circuits.",
        "formula": "P = V × I × cosφ",
        "tools": "Wattmeter, Voltmeter, Ammeter, AC Source",
        "inputs": [("P","Power P (W)"), ("V","Voltage V (V)"), ("I","Current I (A)"), ("cosφ","Power factor cosφ (0-1)")],
        "calc": calc_power
    },
    {
        "title": "Verification of KVL and KCL",
        "desc": "Check sums of voltages (loops) and currents (nodes).",
        "formula": "ΣV = 0, ΣI = 0",
        "tools": "Resistors, Breadboard, Voltmeter, Ammeter",
        "inputs": [("voltages","Loop voltages (comma separated)"), ("currents","Node currents (comma separated)")],
        "calc": calc_kvl_kcl
    },
    {
        "title": "Study of RLC Series Circuit",
        "desc": "Study impedance Z for RLC series circuit.",
        "formula": "Z = √(R² + (X_L - X_C)²)",
        "tools": "R, L, C, Function Generator",
        "inputs": [("R","Resistance R (Ω)"), ("XL","Inductive reactance X_L (Ω)"), ("XC","Capacitive reactance X_C (Ω)")],
        "calc": calc_rlc
    },
    {
        "title": "Measurement of Resistance using Wheatstone Bridge",
        "desc": "Measure unknown Rx using bridge balance.",
        "formula": "R1 / R2 = R3 / Rx",
        "tools": "Wheatstone Bridge Kit, Galvanometer, DC Source",
        "inputs": [("R1","R1 (Ω)"), ("R2","R2 (Ω)"), ("R3","R3 (Ω)")],
        "calc": calc_wheatstone
    },
    {
        "title": "Measurement of Inductance using Maxwell’s Bridge",
        "desc": "Calculate unknown inductance Lx.",
        "formula": "Lx = R2 × R3 × C4",
        "tools": "Maxwell Bridge, Standard Resistors, Capacitor",
        "inputs": [("R2","R2 (Ω)"), ("R3","R3 (Ω)"), ("C4","C4 (F)")],
        "calc": calc_maxwell
    },
    {
        "title": "Determination of Efficiency of a DC Shunt Motor",
        "desc": "Compute motor efficiency.",
        "formula": "Efficiency = (Output/Input) × 100",
        "tools": "DC Motor, Ammeter, Voltmeter, Wattmeter",
        "inputs": [("Output","Output Power (W)"), ("Input","Input Power (W)")],
        "calc": calc_eff_motor
    },
    {
        "title": "Open Circuit and Short Circuit Test of Transformer",
        "desc": "Determine transformer efficiency (single-phase).",
        "formula": "Efficiency = (V2 I2 cosφ)/(V2 I2 cosφ + Pcore + Pcu) × 100",
        "tools": "Transformer, Voltmeter, Ammeter, Wattmeter",
        "inputs": [("V2","Secondary Voltage V2 (V)"), ("I2","Secondary Current I2 (A)"), ("cosφ","Power factor cosφ"), ("Pcore","P_core (W)"), ("Pcu","P_cu (W)")],
        "calc": calc_transformer
    },
    {
        "title": "Measurement of Energy using Energy Meter",
        "desc": "Measure electrical energy using meter.",
        "formula": "Energy (kWh) = (N × K) / 3600",
        "tools": "Energy meter, Load, Voltmeter, Ammeter",
        "inputs": [("N","Revolutions N"), ("K","Meter constant K")],
        "calc": calc_energy
    },
    {
        "title": "Study of Half-Wave Rectifier",
        "desc": "Half-wave rectifier DC value.",
        "formula": "Vdc = Vm/π",
        "tools": "Diode, Transformer, Load, Oscilloscope",
        "inputs": [("Vm","Peak voltage Vm (V)")],
        "calc": calc_rectifier_half
    },
    {
        "title": "Study of Full-Wave Rectifier",
        "desc": "Full-wave rectifier DC value.",
        "formula": "Vdc = 2Vm/π",
        "tools": "Diodes, Transformer, Load, Oscilloscope",
        "inputs": [("Vm","Peak voltage Vm (V)")],
        "calc": calc_rectifier_full
    },
    {
        "title": "Study of Transistor Characteristics",
        "desc": "Find transistor beta (β).",
        "formula": "β = ΔIc/ΔIb",
        "tools": "Transistor, DC Supplies, Ammeter, Voltmeter",
        "inputs": [("dIc","ΔIc (A)"), ("dIb","ΔIb (A)")],
        "calc": calc_transistor
    },
    {
        "title": "Measurement of Capacitance",
        "desc": "Find capacitance from Q and V.",
        "formula": "C = Q/V",
        "tools": "Capacitor, LCR meter or bridge",
        "inputs": [("Q","Charge Q (C)"), ("V","Voltage V (V)")],
        "calc": calc_capacitance
    },
    {
        "title": "Verification of Thevenin’s Theorem",
        "desc": "Compute load current using Thevenin equivalent.",
        "formula": "I_L = Vth / (Rth + R_L)",
        "tools": "Resistors, Source, Ammeter",
        "inputs": [("Vth","Vth (V)"), ("Rth","Rth (Ω)"), ("RL","RL (Ω)")],
        "calc": calc_thevenin
    },
    {
        "title": "Verification of Norton’s Theorem",
        "desc": "Compute load current Using Norton equivalent.",
        "formula": "I_L = IN × (RN / (RN + R_L))",
        "tools": "Resistors, Source, Ammeter",
        "inputs": [("IN","IN (A)"), ("RN","RN (Ω)"), ("RL","RL (Ω)")],
        "calc": calc_norton
    },
]

# ---------------------------
# Root / UI Setup
# ---------------------------
root = tk.Tk()
root.title("Virtual Lab Simulation")
root.geometry("1150x750")
root.configure(bg="#faf8e3")

def clear_window():
    for w in root.winfo_children():
        w.destroy()

# ---------------------------
# LOGIN / SIGNUP (unchanged simple local)
# ---------------------------
def show_login_page():
    clear_window()
    global role, username
    role = tk.StringVar(value="Student")

    tk.Label(root, text="Virtual Lab Simulation", font=("Noto Sans", 24, "bold"),
             fg="#6a2e0e", bg="#faf8e3").pack(pady=15)
    tk.Label(root, text="Electrical and Electronics Engineering Workshop",
             bg="#faf8e3", fg="#6a2e0e", font=("Noto Sans", 11)).pack(pady=(0, 12))

    frame = tk.Frame(root, bg="#fff6c3", padx=40, pady=25)
    frame.pack(pady=6)

    role_frame = tk.Frame(frame, bg="#fff6c3")
    role_frame.pack(pady=8)
    tk.Radiobutton(role_frame, text="Student", variable=role, value="Student", bg="#fff6c3",
                   indicatoron=0, width=12, relief="groove").pack(side="left", padx=8)
    tk.Radiobutton(role_frame, text="Teacher", variable=role, value="Teacher", bg="#fff6c3",
                   indicatoron=0, width=12, relief="groove").pack(side="left", padx=8)

    username_entry = tk.Entry(frame, width=32, font=("Noto Sans", 11))
    username_entry.pack(pady=8)
    username_entry.insert(0, "")

    password_entry = tk.Entry(frame, width=32, font=("Noto Sans", 11), show="*")
    password_entry.pack(pady=8)
    password_entry.insert(0, "")

    def handle_login():
        global username
        u = username_entry.get().strip()
        p = password_entry.get().strip()
        r = role.get()
        if not u or not p:
            messagebox.showerror("Error", "Enter username & password.")
            return
        if u in users:
            upass, urole = users[u]
            if p == upass and r == urole:
                username = u
                show_dashboard()
            elif r != urole:
                messagebox.showerror("Error", f"Account is registered as {urole}. Select the correct role.")
            else:
                messagebox.showerror("Error", "Incorrect password.")
        else:
            messagebox.showerror("Error", "User not found. Please sign up first.")
            show_signup_page()

    tk.Button(frame, text="Sign In", font=("Noto Sans", 11, "bold"),
              bg="#ff6c00", fg="white", width=24, relief="flat",
              command=handle_login).pack(pady=10)

    link = tk.Label(frame, text="New user? Create an account", bg="#fff6c3", fg="#6a2e0e", cursor="hand2")
    link.pack()
    link.bind("<Button-1>", lambda e: show_signup_page())

def show_signup_page():
    clear_window()
    tk.Label(root, text="Virtual Lab Simulation", font=("Noto Sans", 24, "bold"),
             fg="#6a2e0e", bg="#faf8e3").pack(pady=15)
    frame = tk.Frame(root, bg="#fff6c3", padx=40, pady=25)
    frame.pack(pady=6)

    r = tk.StringVar(value="Student")
    role_frame = tk.Frame(frame, bg="#fff6c3")
    role_frame.pack(pady=8)
    tk.Radiobutton(role_frame, text="Student", variable=r, value="Student", bg="#fff6c3",
                   indicatoron=0, width=12, relief="groove").pack(side="left", padx=8)
    tk.Radiobutton(role_frame, text="Teacher", variable=r, value="Teacher", bg="#fff6c3",
                   indicatoron=0, width=12, relief="groove").pack(side="left", padx=8)

    username_entry = tk.Entry(frame, width=32, font=("Noto Sans", 11))
    username_entry.pack(pady=8)
    password_entry = tk.Entry(frame, width=32, font=("Noto Sans", 11), show="*")
    password_entry.pack(pady=8)

    def signup():
        u = username_entry.get().strip()
        p = password_entry.get().strip()
        if not u or not p:
            messagebox.showerror("Error", "Enter username & password.")
            return
        if u in users:
            messagebox.showerror("Error", "Username already exists!")
            return
        users[u] = [p, r.get()]
        save_users(users)
        messagebox.showinfo("Success", "Account created! Please sign in.")
        show_login_page()

    tk.Button(frame, text="Sign Up", font=("Noto Sans", 11, "bold"),
              bg="#ff6c00", fg="white", width=24, relief="flat", command=signup).pack(pady=10)
    tk.Label(frame, text="Already have an account? Sign In", bg="#fff6c3", fg="#6a2e0e", cursor="hand2")\
      .bind("<Button-1>", lambda e: show_login_page())

# ---------------------------
# DASHBOARD (uniform cards with scrollbar)
# ---------------------------
def show_dashboard():
    clear_window()
    tk.Label(root, text=f"Welcome, {username}", font=("Noto Sans", 18, "bold"),
             fg="#6a2e0e", bg="#faf8e3").pack(anchor="w", padx=24, pady=(14, 0))
    tk.Label(root, text=f"Role: {users[username][1]}", bg="#faf8e3", fg="#6a2e0e").pack(anchor="w", padx=24)

    logout_btn = tk.Button(root, text="Logout", font=("Noto Sans", 10),
              bg="#fff6c3", fg="#6a2e0e", relief="solid", command=show_login_page)
    logout_btn.pack(anchor="ne", padx=20, pady=8)

    # Scrollable dashboard
    canvas = tk.Canvas(root, bg="#faf8e3", highlightthickness=0)
    scroll_y = tk.Scrollbar(root, orient="vertical", command=canvas.yview)
    container = tk.Frame(canvas, bg="#faf8e3")
    container.bind("<Configure>", lambda e: canvas.configure(scrollregion=canvas.bbox("all")))
    canvas.create_window((0, 0), window=container, anchor="nw")
    canvas.configure(yscrollcommand=scroll_y.set)
    canvas.pack(side="left", fill="both", expand=True)
    scroll_y.pack(side="right", fill="y")

    # --- Card layout setup ---
    cols = 3
    card_w = 360
    card_h = 210
    padx = 30
    pady = 30

    def on_enter(event):
        event.widget.config(bg="#ffefb3")

    def on_leave(event):
        event.widget.config(bg="#fff6c3")

    for idx, exp in enumerate(experiments):
        r = idx // cols
        c = idx % cols

        # Card container
        card = tk.Frame(container, bg="#fff6c3", bd=1, relief="solid", width=card_w, height=card_h)
        card.grid(row=r, column=c, padx=padx, pady=pady)
        card.grid_propagate(False)

        # Hover effect
        card.bind("<Enter>", on_enter)
        card.bind("<Leave>", on_leave)

        # Inner frame for spacing and padding
        inner = tk.Frame(card, bg="#fff6c3", padx=12, pady=12)
        inner.pack(fill="both", expand=True)

        # Experiment title
        tk.Label(inner, text=exp["title"], font=("Noto Sans", 11, "bold"),
                 fg="#6a2e0e", bg="#fff6c3", wraplength=card_w-36, justify="left").pack(anchor="w")

        # Short description
        tk.Label(inner, text=exp["desc"], font=("Noto Sans", 9),
                 fg="#4a3f2c", bg="#fff6c3", wraplength=card_w-36,
                 justify="left").pack(anchor="w", pady=(6,4))

        # Formula
        tk.Label(inner, text=f"Formula: {exp['formula']}", font=("Noto Sans", 9, "italic"),
                 fg="#ff6c00", bg="#fff6c3", wraplength=card_w-36,
                 justify="left").pack(anchor="w", pady=(0,4))

        # Button
        btn = tk.Button(inner, text="View", bg="#ff6c00", fg="white", relief="flat",
                        activebackground="#ff8a33", activeforeground="white",
                        font=("Noto Sans", 10, "bold"),
                        width=10, command=lambda e=exp: show_experiment_detail(e))
        btn.pack(anchor="center", pady=(8,0))


# ---------------------------
# EXPERIMENT DETAIL (same window)
# ---------------------------
def show_experiment_detail(exp):
    clear_window()
    tk.Button(root, text="← Back", bg="#faf8e3", fg="#6a2e0e", relief="flat", command=show_dashboard).pack(anchor="w", padx=20, pady=8)

    frame = tk.Frame(root, bg="#fff6c3", padx=30, pady=18)
    frame.pack(fill="both", expand=True, padx=40, pady=8)

    tk.Label(frame, text=exp["title"], font=("Noto Sans", 20, "bold"), fg="#6a2e0e", bg="#fff6c3").pack(pady=(6,6))
    tk.Label(frame, text=exp["desc"], bg="#fff6c3", fg="#6a2e0e", wraplength=980, justify="center").pack()
    tk.Label(frame, text=f"Formula: {exp['formula']}", bg="#fff8a6", fg="#6a2e0e",
             relief="solid", bd=1, padx=10, pady=10, font=("Noto Sans", 11, "italic")).pack(fill="x", pady=12)

    tk.Label(frame, text=f"Tools & Measurements: {exp.get('tools','N/A')}", bg="#fff6c3", fg="#6a2e0e", font=("Noto Sans", 10, "bold")).pack(pady=(0,8))

    # Dynamic inputs:
    inputs_frame = tk.Frame(frame, bg="#fff6c3")
    inputs_frame.pack(pady=6)

    entries = {}
    # If inputs are comma-separated-values type (like voltages/currents), show text entry
    for col, (key,label) in enumerate(exp["inputs"]):
        tk.Label(inputs_frame, text=label + ":", bg="#fff6c3").grid(row=0, column=col, padx=12, pady=4)
        e = tk.Entry(inputs_frame, width=16, font=("Noto Sans", 11))
        e.grid(row=1, column=col, padx=12, pady=4)
        entries[key] = e

    result_label = tk.Label(frame, text="", bg="#fff6c3", fg="#6a2e0e", font=("Noto Sans", 12, "bold"))
    result_label.pack(pady=12)

    def parse_inputs():
        parsed = {}
        for k, widget in entries.items():
            text = widget.get().strip()
            if text == "":
                parsed[k] = None
                continue
            # for voltages/currents accept comma-separated numbers
            if k in ("voltages","currents"):
                try:
                    nums = [float(x.strip()) for x in text.split(",") if x.strip()!=""]
                    parsed[k] = nums
                except:
                    raise ValueError(f"{k} must be comma-separated numbers")
            else:
                try:
                    parsed[k] = float(text)
                except:
                    raise ValueError(f"{k} must be numeric")
        return parsed

    def on_calculate():
        try:
            parsed = parse_inputs()
        except ValueError as ve:
            messagebox.showerror("Input error", str(ve))
            return
        # call experiment-specific calc
        try:
            result = exp["calc"](parsed)
            result_label.config(text=result)
        except Exception as e:
            messagebox.showerror("Calculation error", f"Error: {e}")

    calc_btn = tk.Button(frame, text="Calculate", font=("Noto Sans", 12, "bold"),
                         bg="#ff6c00", fg="white", relief="flat", padx=12, pady=6,
                         command=on_calculate)
    calc_btn.pack(pady=6)

# ---------------------------
# Start
# ---------------------------
show_login_page()
root.mainloop()
