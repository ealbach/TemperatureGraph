import random
import math
import time
import tkinter as tk
from collections import deque

from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
from matplotlib.figure import Figure


class TemperatureGraphApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Temperature Graph")
        self.geometry("980x700")
        self.minsize(980, 700)
        self.configure(bg="#f2f2f2")

        self.start_time = time.time()
        self.x_data = deque()
        self.y_data = deque()  # Temperature 1
        self.y_data2 = deque()  # Temperature 2
        self.y_data3 = deque()  # Temperature 3
        self.live_view = True
        self.show_all_data = False
        self.auto_resume_timeout = 60.0
        self._last_user_interaction = None
        self._pan_active = False
        self._pan_last_x = None
        self._pan_last_y = None
        self.manually_zoomed = False

        self._build_ui()
        self._update_data()

    def _build_ui(self):
        header = tk.Label(
            self,
            text="Live Simulated Temperature Data",
            font=("Segoe UI", 18, "bold"),
            bg="#f2f2f2",
            fg="#333333",
        )
        header.pack(pady=12)

        description = tk.Label(
            self,
            text="The chart updates continuously and supports zoom/pan via the toolbar. Live view will resume automatically after a short idle period.",
            font=("Segoe UI", 11),
            bg="#f2f2f2",
            fg="#555555",
        )
        description.pack(pady=(0, 10))

        self.figure = Figure(figsize=(9, 5), dpi=100)
        self.ax = self.figure.add_subplot(111)
        self.ax.set_title("Temperature Sensors")
        self.ax.set_xlabel("Time (seconds)")
        self.ax.set_ylabel("Value")
        self.ax.grid(True, linestyle="--", alpha=0.35)

        self.line, = self.ax.plot([], [], color="#d62728", linewidth=2, label="Temperature 1 (°C)")
        self.line2, = self.ax.plot([], [], color="#2ca02c", linewidth=2, label="Temperature 2 (°C)")
        self.line3, = self.ax.plot([], [], color="#1f77b4", linewidth=2, label="Temperature 3 (°C)")
        self.ax.legend()

        self.canvas = FigureCanvasTkAgg(self.figure, master=self)
        self.canvas.draw()
        self.canvas_widget = self.canvas.get_tk_widget()
        self.canvas_widget.pack(fill=tk.BOTH, expand=True)

        toolbar_frame = tk.Frame(self)
        toolbar_frame.pack(fill=tk.X)
        self.toolbar = NavigationToolbar2Tk(self.canvas, toolbar_frame)
        self.toolbar.update()

        control_frame = tk.Frame(self, bg="#f2f2f2")
        control_frame.pack(fill=tk.X, padx=8, pady=4)

        self.mode_label = tk.Label(
            control_frame,
            text="Data scope: Last 60 seconds",
            font=("Segoe UI", 10),
            bg="#f2f2f2",
            fg="#333333",
        )
        self.mode_label.pack(side=tk.LEFT, padx=(0, 8))

        self.toggle_data_button = tk.Button(
            control_frame,
            text="Show All Data",
            command=self._toggle_data_scope,
            relief=tk.RIDGE,
            padx=8,
            pady=2,
        )
        self.toggle_data_button.pack(side=tk.LEFT, padx=6)

        self.resume_button = tk.Button(
            control_frame,
            text="Resume Live View",
            command=self._resume_live_view,
            state=tk.DISABLED,
            relief=tk.RIDGE,
            padx=8,
            pady=2,
        )
        self.resume_button.pack(side=tk.LEFT, padx=6)

        self.canvas.mpl_connect("button_press_event", self._on_button_press)
        self.canvas.mpl_connect("button_release_event", self._on_button_release)
        self.canvas.mpl_connect("motion_notify_event", self._on_pan_motion)
        self.canvas.mpl_connect("scroll_event", self._on_scroll)

    def _generate_temperature(self, elapsed):
        base_temp = 20.0
        seasonal = 2.0 * math.sin(elapsed * 0.2)
        rapid = 1.0 * math.sin(elapsed * 1.0)
        noise = random.normalvariate(0, 0.5)
        return base_temp + seasonal + rapid + noise

    def _generate_humidity(self, elapsed):
        base_temp = 25.0
        seasonal = 2.5 * math.sin(elapsed * 0.4)
        rapid = 1.2 * math.sin(elapsed * 1.5)
        noise = random.normalvariate(0, 0.5)
        return base_temp + seasonal + rapid + noise

    def _generate_pressure(self, elapsed):
        base_temp = 30.0
        seasonal = 1.8 * math.sin(elapsed * 0.6)
        rapid = 0.8 * math.sin(elapsed * 2.0)
        noise = random.normalvariate(0, 0.5)
        return base_temp + seasonal + rapid + noise

    def _update_data_limits(self):
        if not self.x_data:
            return

        latest = self.x_data[-1]
        if self.show_all_data:
            self.ax.set_xlim(0, latest + 2)
        else:
            self.ax.set_xlim(max(0, latest - 60), latest + 2)

        all_y = list(self.y_data) + list(self.y_data2) + list(self.y_data3)
        if all_y:
            self.ax.set_ylim(min(all_y) - 5, max(all_y) + 5)

    def _on_user_interaction(self, event):
        if event.inaxes is self.ax:
            self.live_view = False
            self._last_user_interaction = time.time()
            self.resume_button.config(state=tk.NORMAL)

    def _on_button_press(self, event):
        if event.inaxes is not self.ax:
            return

        self.live_view = False
        self.resume_button.config(state=tk.NORMAL)

        if event.button == 1:
            self._pan_active = True
            self._pan_last_x = event.xdata
            self._pan_last_y = event.ydata
            self._last_user_interaction = time.time()

    def _on_button_release(self, event):
        if event.button == 1:
            self._pan_active = False
            self._pan_last_x = None
            self._pan_last_y = None
            self._last_user_interaction = time.time()

    def _on_pan_motion(self, event):
        if not self._pan_active or event.inaxes is not self.ax:
            return
        if event.xdata is None or event.ydata is None:
            return
        self._last_user_interaction = time.time()

        dx = self._pan_last_x - event.xdata
        dy = self._pan_last_y - event.ydata
        xmin, xmax = self.ax.get_xlim()
        ymin, ymax = self.ax.get_ylim()

        self.ax.set_xlim(xmin + dx, xmax + dx)
        self.ax.set_ylim(ymin + dy, ymax + dy)
        self.ax.figure.canvas.draw_idle()

        self._pan_last_x = event.xdata
        self._pan_last_y = event.ydata

        self.manually_zoomed = True

    def _on_scroll(self, event):
        if event.inaxes is not self.ax:
            return

        self.live_view = False
        self._last_user_interaction = time.time()
        self.resume_button.config(state=tk.NORMAL)

        if event.xdata is None or event.ydata is None:
            return

        base_scale = 1.2
        if event.button == "up":
            scale_factor = 1 / base_scale
        elif event.button == "down":
            scale_factor = base_scale
        else:
            return

        xdata = event.xdata
        ydata = event.ydata
        xmin, xmax = self.ax.get_xlim()
        ymin, ymax = self.ax.get_ylim()

        new_width = (xmax - xmin) * scale_factor
        new_height = (ymax - ymin) * scale_factor

        relx = (xdata - xmin) / (xmax - xmin)
        rely = (ydata - ymin) / (ymax - ymin)

        new_xmin = xdata - relx * new_width
        new_xmax = xdata + (1 - relx) * new_width
        new_ymin = ydata - rely * new_height
        new_ymax = ydata + (1 - rely) * new_height

        self.ax.set_xlim(new_xmin, new_xmax)
        self.ax.set_ylim(new_ymin, new_ymax)
        self.ax.figure.canvas.draw_idle()

        self.manually_zoomed = True

    def _toggle_data_scope(self):
        self.show_all_data = not self.show_all_data
        self.toggle_data_button.config(
            text="Show Last 60s" if self.show_all_data else "Show All Data"
        )
        mode_text = "Show all data" if self.show_all_data else "Last 60 seconds"
        self.mode_label.config(text=f"Data scope: {mode_text}")
        self.live_view = True
        self.resume_button.config(state=tk.DISABLED)
        self._update_data_limits()
        self.manually_zoomed = False

    def _resume_live_view(self):
        self.live_view = True
        self.resume_button.config(state=tk.DISABLED)
        self._update_data_limits()
        self.manually_zoomed = False

    def _update_data(self):
        elapsed = time.time() - self.start_time
        self.x_data.append(elapsed)
        self.y_data.append(self._generate_temperature(elapsed))
        self.y_data2.append(self._generate_humidity(elapsed))
        self.y_data3.append(self._generate_pressure(elapsed))

        self.line.set_data(self.x_data, self.y_data)
        self.line2.set_data(self.x_data, self.y_data2)
        self.line3.set_data(self.x_data, self.y_data3)

        if self.live_view or (self.show_all_data and not self.manually_zoomed):
            self._update_data_limits()
        elif self._last_user_interaction is not None and not self._pan_active and not self.show_all_data:
            if time.time() - self._last_user_interaction > self.auto_resume_timeout:
                self._resume_live_view()

        self.ax.figure.canvas.draw_idle()
        self.after(500, self._update_data)


if __name__ == "__main__":
    app = TemperatureGraphApp()
    app.mainloop()
