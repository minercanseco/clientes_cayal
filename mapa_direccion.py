"""Vista de la ubicación de la dirección activa, con carga al mostrar la pestaña."""
import tkinter as tk
from tkinter import ttk
import webbrowser

from minimapa_entregas import MinimapaEntregas, coordenadas_validas


class MapaDireccion:
    def __init__(self, parent):
        self.frame = ttk.LabelFrame(parent, text='Ubicación de la dirección')
        self.frame.grid(row=41, column=0, columnspan=2, padx=5, pady=5, sticky='ew')
        self.frame.grid_remove()
        self.canvas = tk.Canvas(self.frame)
        self.canvas.pack()
        ttk.Button(self.frame, text='Recargar mapa', command=self._recargar).pack(anchor='e', padx=5, pady=3)
        self.mapa = MinimapaEntregas(self.frame, self.canvas, alto=180)
        self.coordenadas = None
        self._mostradas = None
        self.mapa.limpiar('Sin ubicación asociada.')
        self.canvas.bind('<Map>', self._mostrar, add='+')
        self.canvas.bind('<Double-1>', self._abrir, add='+')

    def actualizar(self, ubicacion):
        self.coordenadas = coordenadas_validas(ubicacion.get('Latitude'), ubicacion.get('Longitude'))
        if self.coordenadas is None:
            self._mostradas = None
            self.mapa.limpiar('Sin ubicación asociada.')
            self.frame.grid_remove()
        else:
            self.frame.grid()
            if self.canvas.winfo_ismapped():
                self._mostrar()
        # El popup puede conservar el tamaño calculado antes de mostrar el mapa.
        # Esperar a que grid propague el nuevo tamaño antes de ajustarlo.
        self.frame.after_idle(self._ajustar_ventana)

    def _ajustar_ventana(self):
        if not self.frame.winfo_exists():
            return
        ventana = self.frame.winfo_toplevel()
        ventana.update_idletasks()
        ventana.geometry('')

    def _mostrar(self, event=None):
        if self.coordenadas is not None and self.coordenadas != self._mostradas:
            self._mostradas = self.coordenadas
            self.mapa.mostrar(*self.coordenadas)

    def _abrir(self, event=None):
        if self.coordenadas:
            lat, lon = self.coordenadas
            webbrowser.open(f'https://www.google.com/maps/?q={lat},{lon}')

    def _recargar(self):
        self._mostradas = None
        self._mostrar()
