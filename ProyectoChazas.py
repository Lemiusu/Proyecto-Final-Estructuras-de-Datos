import tkinter as tk
from tkinter import messagebox, simpledialog, ttk
from PIL import Image, ImageTk
import math
import os

TIPOS_PERMITIDOS = ["Accesorios", "Almuerzos", "Comida Rapida", "Snacks - Paquetes"]

class NodoLista:
    def __init__(self, valor):
        self.valor = valor
        self.siguiente = None

class Lista:
    def __init__(self):
        self.cabeza = None
        self.longitud = 0
    
    def agregar(self, valor):
        nuevo_nodo = NodoLista(valor)
        if not self.cabeza:
            self.cabeza = nuevo_nodo
        else:
            actual = self.cabeza
            while actual.siguiente:
                actual = actual.siguiente
            actual.siguiente = nuevo_nodo
        self.longitud += 1
    
    def obtener(self, indice):
        if indice < 0 or indice >= self.longitud:
            return None
        actual = self.cabeza
        for _ in range(indice):
            actual = actual.siguiente
        return actual.valor if actual else None
    
    def __iter__(self):
        actual = self.cabeza
        while actual:
            yield actual.valor
            actual = actual.siguiente

class NodoHash:
    def __init__(self, clave, valor):
        self.clave = clave
        self.valor = valor
        self.siguiente = None

class TablaHash:
    def __init__(self, capacidad=97):
        self.capacidad = capacidad
        self.tabla = [None] * capacidad
        self.tamano = 0
    
    def _hash(self, clave):
        return hash(clave) % self.capacidad
    
    def insertar(self, clave, valor):
        indice = self._hash(clave)
        nodo = self.tabla[indice]
        
        while nodo:
            if nodo.clave == clave:
                nodo.valor = valor
                return
            nodo = nodo.siguiente
        
        nuevo_nodo = NodoHash(clave, valor)
        nuevo_nodo.siguiente = self.tabla[indice]
        self.tabla[indice] = nuevo_nodo
        self.tamano += 1
    
    def buscar(self, clave):
        indice = self._hash(clave)
        nodo = self.tabla[indice]
        
        while nodo:
            if nodo.clave == clave:
                return nodo.valor
            nodo = nodo.siguiente
        return None

class NodoBST:
    def __init__(self, chaza):
        self.chaza = chaza
        self.clave = chaza.obtener_promedio()
        self.izquierda = None
        self.derecha = None

class ArbolBST:
    def __init__(self):
        self.raiz = None
    
    def insertar(self, chaza):
        self.raiz = self._insertar(self.raiz, chaza)
    
    def _insertar(self, nodo, chaza):
        if not nodo:
            return NodoBST(chaza)
        
        if chaza.obtener_promedio() < nodo.clave:
            nodo.izquierda = self._insertar(nodo.izquierda, chaza)
        else:
            nodo.derecha = self._insertar(nodo.derecha, chaza)
        return nodo
    
    def _recorrido_inverso(self, nodo, resultado):
        if nodo:
            self._recorrido_inverso(nodo.derecha, resultado)
            resultado.agregar(nodo.chaza)
            self._recorrido_inverso(nodo.izquierda, resultado)
    
    def obtener_top(self, n):
        resultado = Lista()
        self._recorrido_inverso(self.raiz, resultado)
        return resultado

class Grafo:
    def __init__(self):
        self.aristas = Lista()
        self.conexiones = TablaHash()
    
    def agregar_arista(self, arista):
        if not self.contiene_arista(arista):
            self.aristas.agregar(arista)
            self.conexiones.insertar(arista, Lista())
    
    def contiene_arista(self, arista): 
        actual = self.aristas.cabeza
        while actual:
            if actual.valor == arista:
                return True
            actual = actual.siguiente
        return False
    
    def agregar_conexion(self, origen, destino): 
        vecinos = self.conexiones.buscar(origen) or Lista()
        vecinos.agregar(destino)
        self.conexiones.insertar(origen, vecinos)
    
    def obtener_conexiones(self, arista):
        return self.conexiones.buscar(arista) or Lista()
    
    def obtener_todas_conexiones(self):
        todas = Lista()
        actual = self.aristas.cabeza
        while actual:
            origen = actual.valor
            vecinos = self.conexiones.buscar(origen)
            if vecinos:
                vecino_actual = vecinos.cabeza
                while vecino_actual:
                    todas.agregar((origen, vecino_actual.valor))
                    vecino_actual = vecino_actual.siguiente
            actual = actual.siguiente
        return todas

class Chaza:
    def __init__(self, nombre, posicion, tipo="Sin especificar"):
        self.nombre = nombre
        self.posicion = posicion
        self.tipo = tipo
        self.calificaciones = Lista()

    def agregar_calificacion(self, puntaje, comentario=""):
        self.calificaciones.agregar((puntaje, comentario))

    def obtener_promedio(self):
        if self.calificaciones.longitud == 0:
            return 0
        total = 0
        for cal in self.calificaciones:
            total += cal[0]
        return total / self.calificaciones.longitud

    def ultimas_tres(self):
        temp = []
        actual = self.calificaciones.cabeza
        count = 0
        while actual and count < 3:
            temp.append(actual.valor)
            actual = actual.siguiente
            count += 1
        return temp

class CalificacionChazasApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("ChazApp - Universidad Nacional de Colombia")
        self.geometry("900x750")
        
        self.modo = "explorador"    
        self.grafo_chazas = Grafo()
        self.lista_chazas = Lista()
        self.tabla_hash = TablaHash()
        self.arbol_bst = ArbolBST()
        self.chazas_visibles = None
        self.chaza_seleccionada = None
        
        ruta_imagen = os.path.join(os.path.dirname(__file__), "Imagenes", "Campus.png")
        
        try:
            self.imagen_mapa = Image.open(ruta_imagen).resize((900,750))
            self.foto_mapa = ImageTk.PhotoImage(self.imagen_mapa)
        except Exception as e:
            messagebox.showerror("Error", f"No se pudo cargar la imagen: {e}")
            self.destroy()
            return
        
        self.canvas = tk.Canvas(self, width=1100, height=700, highlightthickness=0)
        self.canvas.pack(fill="both", expand=True)
        self.canvas.create_image(0, 0, image=self.foto_mapa, anchor="nw")
        self.canvas.bind("<Button-1>", self.procesar_click_canvas)
        
        self.btn_añadir = tk.Button(self, text="Añadir Chaza", command=self.activar_modo_añadir, cursor="hand2")
        self.btn_añadir.place(x=10, y=10)
        self.btn_filtrar = tk.Button(self, text="Filtrar por Tipo", command=self.filtrar_por_tipo, cursor="hand2")
        self.btn_filtrar.place(x=120, y=10)
        self.btn_top5 = tk.Button(self, text="Top 5 Chazas", command=self.mostrar_top_5, cursor="hand2")
        self.btn_top5.place(x=240, y=10)
        self.btn_buscar = tk.Button(self, text="Buscar Chaza", command=self.buscar_chaza_por_nombre, cursor="hand2")
        self.btn_buscar.place(x=350, y=10)

        self.inicializar_chazas_predefinidas()
        self.redibujar()

    def procesar_click_canvas(self, event):
        if self.modo == "añadir":
            self.agregar_chaza(event)
            self.config(cursor="arrow") 
        else:
            self.seleccionar_chaza(event)

    def seleccionar_chaza(self, event):
        self.config(cursor="hand2")
        umbral = 4
        chazas_a_buscar = []
        if self.chazas_visibles is None:
            actual = self.lista_chazas.cabeza
            while actual:
                chazas_a_buscar.append(actual.valor)
                actual = actual.siguiente
        else:
            actual = self.chazas_visibles.cabeza
            while actual:
                chazas_a_buscar.append(actual.valor)
                actual = actual.siguiente
        
        for chaza in chazas_a_buscar:
            x, y = chaza.posicion
            if math.hypot(event.x - x, event.y - y) <= umbral:
                self.chaza_seleccionada = chaza
                self.redibujar()
                self.mostrar_menu_chaza(chaza)
                return
        self.chaza_seleccionada = None
        self.redibujar()
        self.config(cursor="arrow")

    def buscar_chaza_por_nombre(self):
        nombre = simpledialog.askstring("Buscar Chaza", "Ingrese el nombre de la chaza:")
        if nombre:
            chaza = self.tabla_hash.buscar(nombre)
            if chaza:
                self.chaza_seleccionada = chaza
                self.redibujar()
                self.mostrar_menu_chaza(chaza)
            else:
                messagebox.showerror("Error", f"No se encontró la chaza: {nombre}")

    def filtrar_por_tipo(self):
        top = tk.Toplevel(self)
        top.title("Filtrar por Tipo")
        top.geometry("300x150")
        
        tk.Label(top, text="Seleccione el tipo de chaza:").pack(pady=10)
        
        tipo_var = tk.StringVar()
        tipos = TIPOS_PERMITIDOS + ["Todas las chazas"]
        combo = ttk.Combobox(top, textvariable=tipo_var, values=tipos, state="readonly")
        combo.current(0)
        combo.pack(pady=10)
        
        def aplicar_filtro():
            tipo_seleccionado = tipo_var.get()
            if tipo_seleccionado == "Todas las chazas":
                self.chazas_visibles = None
            else:
                self.chazas_visibles = Lista()
                actual = self.lista_chazas.cabeza
                while actual:
                    if actual.valor.tipo == tipo_seleccionado:
                        self.chazas_visibles.agregar(actual.valor)
                    actual = actual.siguiente
            self.redibujar()
            top.destroy()
        
        btn_aplicar = tk.Button(top, text="Aplicar", command=aplicar_filtro, cursor="hand2")
        btn_aplicar.pack(pady=5)

    def redibujar(self):
        self.canvas.delete("all")
        self.canvas.create_image(0, 0, image=self.foto_mapa, anchor="nw")
        
        aristas = self.grafo_chazas.obtener_todas_conexiones()
        actual_arista = aristas.cabeza
        while actual_arista:
            origen, destino = actual_arista.valor
            chaza_origen = self.tabla_hash.buscar(origen)
            chaza_destino = self.tabla_hash.buscar(destino)
            if chaza_origen and chaza_destino:
                x1, y1 = chaza_origen.posicion
                x2, y2 = chaza_destino.posicion
                self.canvas.create_line(x1, y1, x2, y2, fill="yellow", width=2)
            actual_arista = actual_arista.siguiente
        
        chazas_a_mostrar = []
        if self.chazas_visibles is None:
            actual = self.lista_chazas.cabeza
            while actual:
                chazas_a_mostrar.append(actual.valor)
                actual = actual.siguiente
        else:
            actual = self.chazas_visibles.cabeza
            while actual:
                chazas_a_mostrar.append(actual.valor)
                actual = actual.siguiente
        
        for chaza in chazas_a_mostrar:
            x, y = chaza.posicion
            color = self.obtener_color(chaza.obtener_promedio()) if chaza.calificaciones.longitud > 0 else "#0000ff"

            if chaza == self.chaza_seleccionada:
                self.canvas.create_oval(x-10, y-10, x+10, y+10, fill=color, outline="#FF0000", width=2, tags="chaza")
                self.canvas.create_text(x, y-20, text=chaza.nombre, fill="black", font=("Arial", 10, "bold"))
            else:
                self.canvas.create_oval(x-6, y-6, x+6, y+6, fill=color, outline="black", tags="chaza")
                self.canvas.create_text(x, y-12, text=chaza.nombre, fill="black", font=("Arial", 10))

        if self.modo == 'explorador':
            self.canvas.tag_bind("chaza", "<Enter>", lambda e: self.config(cursor="hand2"))
            self.canvas.tag_bind("chaza", "<Leave>", lambda e: self.config(cursor="arrow"))
        
        self.chaza_seleccionada = None

    def activar_modo_añadir(self):
        self.modo = "añadir"
        self.config(cursor="cross")
        messagebox.showinfo("Modo Añadir", "Modo Añadir activado.\nHaga clic en el mapa para agregar una chaza.")

    def dialogo_calificacion(self, chaza):
        datos = {"puntaje": None, "comentario": ""}
        top = tk.Toplevel(self)
        top.title(f"Nueva Calificación para {chaza.nombre}")
        
        tk.Label(top, text="Ingrese el puntaje (0-5):").pack(pady=5)
        entrada_puntaje = tk.Entry(top, width=10)
        entrada_puntaje.pack(pady=5)
        
        tk.Label(top, text="Ingrese un comentario (opcional):").pack(pady=5)
        entrada_comentario = tk.Entry(top, width=40)
        entrada_comentario.pack(pady=5)
        
        def confirmar():
            try:
                puntaje = float(entrada_puntaje.get())
            except ValueError:
                messagebox.showerror("Error", "Debe ingresar un puntaje válido (número).")
                return
            if puntaje < 0 or puntaje > 5:
                messagebox.showerror("Error", "El puntaje debe estar entre 0 y 5.")
                return
            datos["puntaje"] = puntaje
            datos["comentario"] = entrada_comentario.get().strip()
            top.destroy()
        
        def cancelar():
            top.destroy()
        
        btn_confirmar = tk.Button(top, text="Aceptar", command=confirmar)
        btn_confirmar.pack(side="left", padx=10, pady=10)
        btn_cancelar = tk.Button(top, text="Cancelar", command=cancelar)
        btn_cancelar.pack(side="right", padx=10, pady=10)
        
        top.grab_set()
        self.wait_window(top)
        return datos["puntaje"], datos["comentario"]

    def agregar_calificacion(self, chaza):
        puntaje, comentario = self.dialogo_calificacion(chaza)
        if puntaje is None:
            return
        
        chaza.agregar_calificacion(puntaje, comentario)
        self.arbol_bst.insertar(chaza)
        self.chaza_seleccionada = None
        self.redibujar()

    def agregar_chaza(self, event):
        nombre, tipo = self.dialogo_datos_chaza()
        if not nombre or not tipo:
            return
        posicion = (event.x, event.y)
        nueva_chaza = Chaza(nombre, posicion, tipo)
        self.lista_chazas.agregar(nueva_chaza)
        self.tabla_hash.insertar(nombre, nueva_chaza)
        self.arbol_bst.insertar(nueva_chaza)
        self.grafo_chazas.agregar_arista(nueva_chaza.nombre)
        self.modo = "explorador"
        self.redibujar()
        messagebox.showinfo("Modo Explorador", "Chaza agregada. Ahora en modo explorador.")

    def dialogo_datos_chaza(self):
        datos = {"nombre": None, "tipo": None}
        top = tk.Toplevel(self)
        top.title("Nueva Chaza")
        
        tk.Label(top, text="Nombre de la chaza:").pack(pady=5)
        entrada_nombre = tk.Entry(top, width=30)
        entrada_nombre.pack(pady=5)
        
        tk.Label(top, text="Tipo de Chaza:").pack(pady=5)
        tipo_var = tk.StringVar(top)
        tipo_var.set(TIPOS_PERMITIDOS[0])
        combo_tipo = ttk.Combobox(top, textvariable=tipo_var, values=TIPOS_PERMITIDOS, state="readonly")
        combo_tipo.pack(pady=5)
        
        def confirmar():
            nombre_ingresado = entrada_nombre.get().strip()
            if not nombre_ingresado:
                messagebox.showerror("Error", "Debe ingresar un nombre.")
                return
            datos["nombre"] = nombre_ingresado
            datos["tipo"] = tipo_var.get()
            top.destroy()
        
        def cancelar():
            top.destroy()
        
        tk.Button(top, text="Aceptar", command=confirmar).pack(side="left", padx=20, pady=10)
        tk.Button(top, text="Cancelar", command=cancelar).pack(side="right", padx=20, pady=10)
        
        top.grab_set()
        self.wait_window(top)
        return datos["nombre"], datos["tipo"]

    def mostrar_menu_chaza(self, chaza):
        promedio = chaza.obtener_promedio()
        if chaza.calificaciones.longitud == 0:
            info_calif = "Todavía no ha sido calificada."
        else:
            ultimas = chaza.ultimas_tres()
            info_calif = "\n".join([
                f"{cal[0]} estrellas. Comentario: {cal[1]}" if cal[1] else f"{cal[0]} estrellas"
                for cal in ultimas
            ])
        mensaje = (f"Chaza: {chaza.nombre}\nTipo: {chaza.tipo}\nPromedio: {promedio:.2f}\n\n"
                   f"Últimas calificaciones:\n{info_calif}")
        respuesta = messagebox.askyesno("Información Chaza", mensaje + "\n\n¿Desea agregar una nueva calificación?")
        if respuesta:
            self.agregar_calificacion(chaza)
        self.redibujar()

    def obtener_color(self, calificacion):
        ratio = calificacion / 5.0
        ratio = max(0.0, min(ratio, 1.0))

        if ratio < 0.5:
            red = 255
            green = int(2 * ratio * 255) 
        else:
            red = int(255 - 2 * (ratio - 0.5) * 255)
            green = 255

        blue = 0
        return f"#{red:02x}{green:02x}{blue:02x}"

    def mostrar_top_5(self):
        top_lista = self.arbol_bst.obtener_top(5)
        if top_lista.longitud == 0:
            messagebox.showinfo("Top 5 Chazas", "No hay chazas registradas.")
            return
        
        info = "Top 5 Chazas (por promedio):\n\n"
        contador = 1
        actual = top_lista.cabeza
        while actual and contador <= 5:
            chaza = actual.valor
            info += f"{contador}. {chaza.nombre} ({chaza.tipo}): Promedio = {chaza.obtener_promedio():.2f}\n"
            actual = actual.siguiente
            contador += 1
        messagebox.showinfo("Top 5 Chazas", info)
    def inicializar_chazas_predefinidas(self):

        chaza1 = Chaza("AniChaza", (550, 550), "Accesorios")
        chaza1.agregar_calificacion(4.5, "Muy buena atención")
        chaza1.agregar_calificacion(5.0, "Excelente calidad")

        chaza2 = Chaza("Bowls 9k", (612, 370), "Almuerzos")
        chaza2.agregar_calificacion(3.5, "Buen sabor")
        chaza2.agregar_calificacion(4.0, "Rápido servicio")

        chaza3 = Chaza("RapiChaza", (300, 500), "Comida Rapida")
        chaza3.agregar_calificacion(2.5, "Regular")
        chaza3.agregar_calificacion(3.0, "Podría mejorar")

        chaza4 = Chaza("PalHueco", (750, 530), "Snacks - Paquetes")
        chaza4.agregar_calificacion(4.0, "Buenos precios")
        chaza4.agregar_calificacion(4.5, "Variedad de productos")

        chaza5 = Chaza("PintaNueva", (600, 500), "Accesorios")
        chaza5.agregar_calificacion(5.0, "Increíble")
        chaza5.agregar_calificacion(4.5, "Muy recomendada")

        for chaza in [chaza1, chaza2, chaza3, chaza4, chaza5]:
            self.lista_chazas.agregar(chaza)
            self.tabla_hash.insertar(chaza.nombre, chaza)
            self.arbol_bst.insertar(chaza)
            self.grafo_chazas.agregar_arista(chaza.nombre)

def main():
    app = CalificacionChazasApp()
    app.mainloop()

if __name__ == "__main__":
    main()