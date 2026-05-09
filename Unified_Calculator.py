from tkinter import *
import math
import re

# ================= GLOBAL =================
expr = ""
history = []

# ================= BASIC FUNCTIONS =================
def press(key):
    global expr
    expr = display.get() + str(key)
    display.set(expr)

def clear():
    global expr
    expr = ""
    display.set("")

def backspace():
    global expr
    expr = display.get()[:-1]
    display.set(expr)

def apply_func(func):
    global expr
    try:
        val = float(display.get())
        result = func(val)
        display.set(result)
        expr = str(result)
    except:
        display.set("Error")

# ================= SYMBOLIC =================
def solve_symbolic(expr):
    try:
        expr = expr.replace(" ", "")
        pattern = r'([+-]?\d*\.?\d*)([a-zA-Z])'
        terms = re.findall(pattern, expr)

        if not terms:
            return None

        variables = set([var for _, var in terms])
        if len(variables) != 1:
            return None

        var = variables.pop()

        expr = expr.replace("-", "+-")
        split_terms = expr.split("+")

        total = 0
        for term in split_terms:
            if var in term:
                coeff = term.replace(var, "")

                if coeff in ["", "+"]:
                    coeff = 1
                elif coeff == "-":
                    coeff = -1
                else:
                    coeff = float(coeff)

                total += coeff
            else:
                return None

        return f"{total}{var}"

    except:
        return None

# ================= HISTORY POPUP =================
def open_history():
    hist_win = Toplevel(root)
    hist_win.title("History")
    hist_win.geometry("300x400")

    listbox = Listbox(hist_win)
    listbox.pack(fill="both", expand=True)

    for item in history:
        listbox.insert(END, item)

    def reuse(event):
        if not listbox.curselection():
            return
        selection = listbox.get(listbox.curselection())
        result = selection.split("=")[-1].strip()
        display.set(result)
        hist_win.destroy()

    listbox.bind("<<ListboxSelect>>", reuse)

    Button(hist_win, text="Clear History",
           command=lambda: (history.clear(), listbox.delete(0, END)))\
        .pack(pady=5)

# ================= EQUAL =================
def equal(event=None):
    global expr
    try:
        expr = display.get()

        symbolic = solve_symbolic(expr)
        if symbolic:
            display.set(symbolic)
            history.append(f"{expr} = {symbolic}")
            expr = symbolic
            return

        result = str(eval(expr))
        display.set(result)

        history.append(f"{expr} = {result}")
        expr = result

    except:
        display.set("Error")
        expr = ""

# ================= KEYBOARD =================
def key_handler(event):
    if event.keysym == "Return":
        equal()
    elif event.keysym == "Escape":
        clear()

# ================= FRAME SWITCH =================
def show_frame(frame):
    for f in (basic_frame, emi_frame, health_frame):
        f.pack_forget()
    frame.pack(fill="both", expand=True)

# ================= MAIN =================
root = Tk()
root.title("Unified Calculator")
root.geometry("800x500")
root.configure(bg="#1e1e1e")
root.bind("<Key>", key_handler)

# ================= LEFT MENU =================
menu = Frame(root, bg="#2c2c2c", width=140)
menu.pack(side="left", fill="y")

Button(menu, text="Basic", command=lambda: show_frame(basic_frame), width=15).pack(pady=5)
Button(menu, text="EMI", command=lambda: show_frame(emi_frame), width=15).pack(pady=5)
Button(menu, text="Health", command=lambda: show_frame(health_frame), width=15).pack(pady=5)

# 👉 NEW: History button here
Button(menu, text="History", command=open_history, width=15).pack(pady=5)

# ================= CONTENT =================
content = Frame(root, bg="#1e1e1e")
content.pack(side="left", fill="both", expand=True)

display = StringVar()

# ================= BASIC FRAME =================
basic_frame = Frame(content, bg="#1e1e1e")

Entry(basic_frame, textvariable=display, font=("Arial", 20),
      bg="white", fg="black", justify="right")\
    .grid(row=0, column=0, columnspan=5, sticky="nsew")

for i in range(8):
    basic_frame.grid_rowconfigure(i, weight=1)
for i in range(5):
    basic_frame.grid_columnconfigure(i, weight=1)

btn = {"font": ("Arial", 12), "bg": "#3c3f41", "fg": "white"}

# TOP ROW
Button(basic_frame, text="(", command=lambda: press("("), **btn).grid(row=1,column=0,sticky="nsew")
Button(basic_frame, text=")", command=lambda: press(")"), **btn).grid(row=1,column=1,sticky="nsew")
Button(basic_frame, text="/", command=lambda: press("/"), **btn).grid(row=1,column=2,sticky="nsew")
Button(basic_frame, text="C", command=clear, **btn).grid(row=1,column=3,sticky="nsew")
Button(basic_frame, text="⌫", command=backspace, **btn).grid(row=1,column=4,sticky="nsew")

layout = [
    ('7','8','9','*','√'),
    ('4','5','6','-','x²'),
    ('1','2','3','+','1/x'),
    ('0','.','=','%','log'),
]

for r, row in enumerate(layout, start=2):
    for c, val in enumerate(row):
        if val == "=":
            cmd = equal
        elif val == "√":
            cmd = lambda: apply_func(math.sqrt)
        elif val == "x²":
            cmd = lambda: apply_func(lambda x: x*x)
        elif val == "1/x":
            cmd = lambda: apply_func(lambda x: 1/x)
        elif val == "log":
            cmd = lambda: apply_func(math.log10)
        elif val == "%":
            cmd = lambda: press("/100")
        else:
            cmd = lambda v=val: press(v)

        Button(basic_frame, text=val, command=cmd, **btn)\
            .grid(row=r, column=c, sticky="nsew")

# SCIENTIFIC
Button(basic_frame, text="sin", command=lambda: apply_func(lambda x: math.sin(math.radians(x))), **btn).grid(row=6,column=0,sticky="nsew")
Button(basic_frame, text="cos", command=lambda: apply_func(lambda x: math.cos(math.radians(x))), **btn).grid(row=6,column=1,sticky="nsew")
Button(basic_frame, text="tan", command=lambda: apply_func(lambda x: math.tan(math.radians(x))), **btn).grid(row=6,column=2,sticky="nsew")
Button(basic_frame, text="π", command=lambda: press(str(math.pi)), **btn).grid(row=6,column=3,sticky="nsew")
Button(basic_frame, text="e", command=lambda: press(str(math.e)), **btn).grid(row=6,column=4,sticky="nsew")

# ================= EMI =================
emi_frame = Frame(content)

loan, rate, time, emi_res = StringVar(), StringVar(), StringVar(), StringVar()

def calc_emi():
    try:
        P = float(loan.get())
        R = float(rate.get())/(12*100)
        N = int(time.get())
        emi = (P*R*(1+R)**N)/((1+R)**N - 1)
        emi_res.set(round(emi,2))
    except:
        emi_res.set("Error")

Label(emi_frame,text="Loan Amount").grid(row=0,column=0)
Entry(emi_frame,textvariable=loan).grid(row=0,column=1)

Label(emi_frame,text="Interest Rate (%)").grid(row=1,column=0)
Entry(emi_frame,textvariable=rate).grid(row=1,column=1)

Label(emi_frame,text="Months").grid(row=2,column=0)
Entry(emi_frame,textvariable=time).grid(row=2,column=1)

Button(emi_frame,text="Calculate EMI",command=calc_emi)\
    .grid(row=3,column=0,columnspan=2)

Label(emi_frame,textvariable=emi_res).grid(row=4,column=0,columnspan=2)

# ================= HEALTH =================
health_frame = Frame(content)

w, h, bmi = StringVar(), StringVar(), StringVar()

def calc_bmi():
    try:
        weight = float(w.get())
        height_cm = float(h.get())

        height_m = height_cm / 100
        value = weight/(height_m**2)

        bmi.set(round(value,2))
    except:
        bmi.set("Error")

Label(health_frame,text="Weight (kg)").grid(row=0,column=0)
Entry(health_frame,textvariable=w).grid(row=0,column=1)

Label(health_frame,text="Height (cm)").grid(row=1,column=0)
Entry(health_frame,textvariable=h).grid(row=1,column=1)

Button(health_frame,text="Calculate BMI",command=calc_bmi)\
    .grid(row=2,column=0,columnspan=2)

Label(health_frame,textvariable=bmi).grid(row=3,column=0,columnspan=2)

# ================= DEFAULT =================
show_frame(basic_frame)

root.mainloop()