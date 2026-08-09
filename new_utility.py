from tkinter import *
from tkinter import ttk
import sys, time, wmi, os, re
import psutil as pt
import cpuinfo
import subprocess as sp
from datetime import datetime as dt
from string import ascii_uppercase as au


class CpuInfo():
    def __init__(self):
        self.all_info = cpuinfo.get_cpu_info()
        self.cpu_brand = self.all_info.get("brand_raw")
        self.arch_string = self.all_info.get("arch")
        self.l2_cache_size = f"{self.all_info.get('l2_cache_line_size'):.2f}"
        self.l2_cache_size = self.l2_cache_size.split(".")
        self.l2_cache_size[0] = f"{int(self.l2_cache_size[0]):,}"
        self.l2_cache_size = '.'.join(self.l2_cache_size)
        self.cpu_count = pt.cpu_count(logical=FALSE)
        self.cpu_count_logical = pt.cpu_count()
        self.bios = wmi.WMI().Win32_BIOS()[0]
        self.ram = wmi.WMI().Win32_PhysicalMemory()
        self.bb = wmi.WMI().Win32_Baseboard()
        self.disks = self.browse_disks()


    def processor(self):
        self.prefixes = {2: "DualCore", 4: "QuadCore", 6: "HexaCore",
                         8: "OctaCore", 10: "DecaCore", 12: "DoDecaCore"}
        self.prefix = self.prefixes.get(self.cpu_count, f"{self.cpu_count}Core")
        self._match = re.search(r"(Intel.*?[iI][0-9].*?|AMD.*?[rR]yzen.*?)(?:\s+@|$)",
                                self.cpu_brand)
        self.model = self._match.group(1).replace('(R)', '').replace("(TM)", '').strip() \
                     if self._match else self.cpu_brand
        return f"{self.prefix} {self.model}" if self.prefix else self.model


    def cpu_frequency(self):
        s = pt.cpu_freq()
        return {"current": s.current, "minimum": s.min,
                "maximum": s.max}


    def cpu_stats(self):
        return pt.cpu_percent(percpu=TRUE)


    def bios_info(self):
        return {"name": self.bios.Manufacturer,
                "bios_version": self.bios.SMBIOSBIOSVersion,
                "smbios_version": f"{self.bios.SMBIOSMajorVersion}\
.{self.bios.SMBIOSMinorVersion}",
                "release_date": f"{self.bios.ReleaseDate[6:8]}-\
{self.bios.ReleaseDate[4:6]}-{self.bios.ReleaseDate[0:4]}"}


    def motherboard_info(self):
        d = {}
        for i in self.bb:
            d["manufacturer"] = i.Manufacturer
            d["model"] = i.Product
            d["serial_number"] = i.SerialNumber
            d["version"] = i.Version
        return d


    def ram_info(self):
        mem_map = {26: "DDR4", 25: "DDR3", 24: "DDR3",
                   23: "DDR2", 17: "DDR"}
        mods = []
        for i in self.ram:
            code = i.SMBIOSMemoryType
            ram_type = mem_map.get(code, "Unknown")
            speed = i.Speed or 0
            cap = int(i.Capacity) / (1024 ** 3)  # gigabytes
            loc = i.DeviceLocator or "Unknown"
            man = i.Manufacturer or "Unknown"
            num = i.SerialNumber
            mods.append({"type": ram_type, "speed": speed, "capacity": cap,
                         "location": loc,
                         "serial_number": num, "module_name": f"{man} {i.PartNumber.strip()}"})
            
        for i in wmi.WMI().Win32_PhysicalMemoryArray():
            mods[0]["count"] = i.MemoryDevices
            break
        
        return {"type": f"{mods[0]['type']}-{mods[0]['speed']} SDRAM",
                "capacity_gb": mods[0]["capacity"], "serial_number": mods[0]["serial_number"],
                "module_name": mods[0]["module_name"],
                "count": mods[0]["count"]}


    def physical_ram_stats(self):
        t = pt.virtual_memory()
        return {"total": t.total, "used": t.used, "free": t.free,
                "percent": t.percent}


    def virtual_ram_stats(self):
        t = pt.swap_memory()
        return {"total": t.total, "used": t.used,
                "free": t.free,
                "percent": t.percent}


    def browse_disks(self):
        d = []
        for i in au:
            if os.path.exists(f"{i}:\\"):
                d.append(i)
                
        for i in d:
            try:
                u = pt.disk_usage(f"{i}:\\")
            except PermissionError:
                d.remove(i)
        return d


    def browse_disk_volumes(self):
        d = []
        for i, disk in enumerate(wmi.WMI().Win32_LogicalDisk()):
            if bool(disk.VolumeSerialNumber) is False:
                continue
            sn = disk.VolumeSerialNumber
            form = f"{sn[:4]}-{sn[4:]}"
            d.append(form)
        return d
    

class App(Tk):
    def __init__(self):
        Tk.__init__(self)
        self.cpu = CpuInfo()
        self["background"] = "#000000"
        self.geometry("926x1050")
        self.application_title = "CPU, RAM, Disks monitor bar"
        self.title(self.application_title)
        self.resizable(height=FALSE, width=FALSE)
        self.overrideredirect(TRUE)
        self.date_time_frame_title = "DATE AND TIME"
        self.exit_button_title = "Exit"
        self.format_lab_title = "Time Format"
        self.quick_functions_title = "QUICK FUNCTIONS"
        self.func1_lab_title = "Display Mode"
        self.func2_lab_title = "Language"
        self.func3_lab_title = "Moving"
        self.cpu_button_title = "CPU"
        self.ram_button_title = "RAM"
        self.disk_button_title = "Disks"
        self.general_info_frame_title = "GENERAL INFO"
        self.brand_title_text = "Name"
        self.arch_title_text = "Architecture Type"
        self.proc_title_text = "Processor"
        self.cache_l2_title_text = "L2 Data Cache, KB/core"
        self.cpu_min_freq_title_text = "Min. Frequency, MHz"
        self.cpu_max_freq_title_text = "Max. Frequency, MHz"
        self.cpu_cur_freq_title_text = "Cur. Frequency, MHz"
        self.cpu_load_frame_title = "CPU CORE LOADING"
        self.core_title = "Core"
        self.bios_frame_title = "ABOUT BIOS"
        self.bios_version_title_text = "BIOS Version"
        self.bios_name_title_text = "Name"
        self.smbios_version_title_text = "SMBIOS Version"
        self.bios_release_title_text = "Release Date"
        self.ram_info_frame_title = "GENERAL INFO"
        self.module_name_title_text = "Name"
        self.serial_number_title_text = "Serial Number"
        self.module_size_title_text = "Capacity, GB"
        self.ram_type_title_text = "Memory Type"
        self.ram_count_title_text = "Number of Slots"
        self.motherboard_frame_title = "ABOUT MOTHERBOARD"
        self.mb_name_title_text = "Name"
        self.mb_model_title_text = "Model"
        self.mb_serial_number_title_text = "Serial Number"
        self.mb_version_title_text = "Version"
        self.physical_ram_frame_title = "PHYSICAL RAM USAGE STATISTICS"
        self.virtual_ram_frame_title = "VIRTUAL RAM USAGE STATISTICS (SWAP FILE)"
        self.ram_total_title_text = "Total, MB"
        self.ram_used_title_text = "Used, MB"
        self.ram_free_title_text = "Free, MB"
        self.ram_percent_title_text = "Percent"
        self.disk_table_frame_title = "DISKS USAGE STATISTICS"
        self.gen_title = "Name"
        self.disk_total_title = "Total, GB"
        self.disk_used_title = "Used, GB"
        self.disk_free_title = "Free, GB"
        self.disk_percent_title = "Percent"
        self.tom_id_title = "Volume ID"
        self.time_types = ["12 h", "24 h"]
        self.display_modes = ["Hide", "Don't hide"]
        self.moving_options = ["Yes", "No"]
        self.language_list = ["English", "Deutsch", "Français", "Español",
                              "Italiano", "Română", "Беларуская", "Български",
                              "Қазақша", "Македонски", "Русский", "Српски"]
        self.combo_style = ttk.Style()
        self.combo_style.theme_use("winnative")
        self.combo_style.configure("TCombobox", foreground="#ffffff",
                                   background="#000000",
                                   fieldbackgrpund="#ffffff",
                                   selectforeground="#ffffff",
                                   selectbackground="#0000a5",
                                   font="Courier 20")
        self.progress_style = ttk.Style()
        self.progress_style.theme_use("clam")
        self.progress_style.configure("Horizontal.TProgressbar",
                                      background="#00ff00",
                                      troughcolor="#000000",
                                      thickness=20)
        self.main_set_ui()
        self.default_set_ui()


    def main_set_ui(self):
        self.exit_button = Button(self, text=self.exit_button_title,
                                  font="Courier 24", foreground="#ffffff",
                                  background="#930000", command=self.exit,
                                  activeforeground="#ffffff",
                                  activebackground="#930000")
        self.exit_button.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.date_time_frame = LabelFrame(self, text=self.date_time_frame_title,
                                          font="Courier 16", foreground="#7f7f7f",
                                          background="#000000")
        self.date_time_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.date_time_label = Label(self.date_time_frame, text="dd-mm-yyyy hh:mm:ss",
                                     font="Courier 24", foreground="#ffffff",
                                     background="#000000", width="20", justify=LEFT,
                                     anchor=W)
        self.date_time_label.pack(fill=X, expand=TRUE)
        self.quick_functions = LabelFrame(self, text=self.quick_functions_title,
                                          font="Courier 16", foreground="#7f7f7f",
                                          background="#000000")
        self.quick_functions.pack(side=TOP, fill=BOTH, expand=TRUE, anchor=N)
        self.format_frame = Frame(self.quick_functions, background="#000000")
        self.format_frame.pack(side=TOP, fill=X, expand=TRUE)
        self.format_lab = Label(self.format_frame, text=self.format_lab_title,
                                font="Courier 18", foreground="#ffffff",
                                background="#000000", width="20", justify=LEFT,
                                anchor=W)
        self.format_lab.pack(side=LEFT)
        self.time_formats = ttk.Combobox(self.format_frame,
                                         values=self.time_types,
                                         font="Courier 18", style="TCombobox",
                                         state="readonly", width="14", justify=RIGHT)
        self.time_formats.current(1)
        self.time_formats.pack(side=RIGHT)
        self.func1 = Frame(self.quick_functions, background="#000000")
        self.func1.pack(side=TOP, fill=X, expand=TRUE)
        self.func1_lab = Label(self.func1, text=self.func1_lab_title,
                               font="Courier 18", foreground="#ffffff",
                               background="#000000", width="27",
                               justify=LEFT, anchor=W)
        self.func1_lab.pack(side=LEFT)
        self.func1_mode = ttk.Combobox(self.func1, values=self.display_modes,
                                       font="Courier 18", style="TCombobox",
                                       state="readonly", width="14", justify=RIGHT)
        self.func1_mode.current(1)
        self.bind_class("Tk", "<Enter>", self.enter_mouse)
        self.bind_class("Tk", "<Leave>", self.leave_mouse)
        self.func1_mode.pack(side=RIGHT)
        self.func2 = Frame(self.quick_functions, background="#000000")
        self.func2.pack(side=TOP, fill=X, expand=TRUE)
        self.func2_lab = Label(self.func2, text=self.func2_lab_title,
                               font="Courier 18", foreground="#ffffff",
                               background="#000000", width="16",
                               justify=LEFT, anchor=W)
        self.func2_lab.pack(side=LEFT)
        self.func2_mode = ttk.Combobox(self.func2, values=self.language_list,
                                       font="Courier 18", style="TCombobox",
                                       state="readonly", width="14", justify=RIGHT)
        self.func2_mode.current(0)
        self.func2_mode.bind("<<ComboboxSelected>>", self.change_language)
        self.func2_mode.pack(side=RIGHT)
        self.func3 = Frame(self.quick_functions, background="#000000")
        self.func3.pack(side=TOP, fill=X, expand=TRUE)
        self.func3_lab = Label(self.func3, text=self.func3_lab_title,
                               font="Courier 18", foreground="#ffffff",
                               background="#000000", width="16",
                               justify=LEFT, anchor=W)
        self.func3_lab.pack(side=LEFT)
        self.func3_mode = ttk.Combobox(self.func3, values=self.moving_options,
                                       font="Courier 18", style="TCombobox",
                                       state="readonly", width="14", justify=RIGHT)
        self.func3_mode.current(1)
        self.func3_mode.bind("<<ComboboxSelected>>", self.movement)
        self.func3_mode.pack(side=RIGHT)
        self.app_bar = Frame(self, background="#000000")
        self.app_bar.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.cpu_button = Button(self.app_bar, text=self.cpu_button_title,
                                 font="Courier 18", foreground="#ffffff",
                                 background="#005800", command=self.cpu_view,
                                 width="15")
        self.cpu_button.pack(side=LEFT, fill=X, expand=TRUE)
        self.ram_button = Button(self.app_bar, text=self.ram_button_title,
                                 font="Courier 18", foreground="#ffffff",
                                 background="#000000", command=self.ram_view,
                                 activeforeground="#ffffff",
                                 activebackground="#000000",
                                 width="15")
        self.ram_button.pack(side=LEFT, fill=X, expand=TRUE)
        self.disk_button = Button(self.app_bar, text=self.disk_button_title,
                                  font="Courier 18", foreground="#ffffff",
                                  background="#000000", command=self.disk_view,
                                  activeforeground="#ffffff",
                                  activebackground="#000000",
                                  width="15")
        self.disk_button.pack(side=LEFT, fill=X, expand=TRUE)
        self.general_info_frame = LabelFrame(self, text=self.general_info_frame_title,
                                             font="Courier 16", foreground="#7f7f7f",
                                             background="#000000")
        self.brand_frame = Frame(self.general_info_frame, background="#000000")
        self.brand_title = Label(self.brand_frame, text=self.brand_title_text,
                                 font="Courier 18", foreground="#ffff00",
                                 background="#000000", width="25",
                                 justify=LEFT, anchor=W)
        self.proc_frame = Frame(self.general_info_frame, background="#000000")
        self.proc_title = Label(self.proc_frame, text=self.proc_title_text,
                                font="Courier 18", foreground="#ffff00",
                                background="#000000", width="25",
                                justify=LEFT, anchor=W)
        self.arch_frame = Frame(self.general_info_frame, background="#000000")
        self.arch_title = Label(self.arch_frame, text=self.arch_title_text,
                                font="Courier 18", foreground="#ffff00",
                                background="#000000", width="25",
                                justify=LEFT, anchor=W)
        self.cache_l2_frame = Frame(self.general_info_frame, background="#000000")
        self.cache_l2_title = Label(self.cache_l2_frame, text=self.cache_l2_title_text,
                                    font="Courier 18", foreground="#ffff00",
                                    background="#000000",
                                    justify=LEFT, anchor=W)
        self.cpu_min_freq_frame = Frame(self.general_info_frame, background="#000000")
        self.cpu_min_freq_title = Label(self.cpu_min_freq_frame,
                                        text=self.cpu_min_freq_title_text,
                                        font="Courier 18", foreground="#ffff00",
                                        background="#000000",
                                        justify=LEFT, anchor=W)
        self.cpu_max_freq_frame = Frame(self.general_info_frame, background="#000000")
        self.cpu_max_freq_title = Label(self.cpu_max_freq_frame,
                                        text=self.cpu_max_freq_title_text,
                                        font="Courier 18", foreground="#ffff00",
                                        background="#000000",
                                        justify=LEFT, anchor=W)
        self.cpu_cur_freq_frame = Frame(self.general_info_frame, background="#000000")
        self.cpu_cur_freq_title = Label(self.cpu_cur_freq_frame,
                                        text=self.cpu_cur_freq_title_text,
                                        font="Courier 18", foreground="#ffff00",
                                        background="#000000",
                                        justify=LEFT, anchor=W)
        self.motherboard_frame = LabelFrame(self, text=self.motherboard_frame_title,
                                            font="Courier 16", foreground="#7f7f7f",
                                            background="#000000")
        self.mb_name_frame = Frame(self.motherboard_frame, background="#000000")
        self.mb_name_title = Label(self.mb_name_frame,
                                   text=self.mb_name_title_text,
                                   font="Courier 18", foreground="#ffff00",
                                   background="#000000",
                                   justify=LEFT, anchor=W)
        self.mb_model_frame = Frame(self.motherboard_frame, background="#000000")
        self.mb_model_title = Label(self.mb_model_frame,
                                    text=self.mb_model_title_text,
                                    font="Courier 18", foreground="#ffff00",
                                    background="#000000",
                                    justify=LEFT, anchor=W)
        self.mb_serial_number_frame = Frame(self.motherboard_frame, background="#000000")
        self.mb_serial_number_title = Label(self.mb_serial_number_frame,
                                            text=self.mb_serial_number_title_text,
                                            font="Courier 18", foreground="#ffff00",
                                            background="#000000",
                                            justify=LEFT, anchor=W)
        self.mb_version_frame = Frame(self.motherboard_frame, background="#000000")
        self.mb_version_title = Label(self.mb_version_frame,
                                      text=self.mb_version_title_text,
                                      font="Courier 18", foreground="#ffff00",
                                      background="#000000",
                                      justify=LEFT, anchor=W)
        self.bios_frame = LabelFrame(self, text=self.bios_frame_title,
                                     font="Courier 16", foreground="#7f7f7f",
                                     background="#000000")
        self.bios_name_frame = Frame(self.bios_frame, background="#000000")
        self.bios_name_title = Label(self.bios_name_frame,
                                     text=self.bios_name_title_text,
                                     font="Courier 18", foreground="#ffff00",
                                     background="#000000",
                                     justify=LEFT, anchor=W)
        self.bios_version_frame = Frame(self.bios_frame, background="#000000")
        self.bios_version_title = Label(self.bios_version_frame,
                                        text=self.bios_version_title_text,
                                        font="Courier 18", foreground="#ffff00",
                                        background="#000000",
                                        justify=LEFT, anchor=W)
        self.smbios_version_frame = Frame(self.bios_frame, background="#000000")
        self.smbios_version_title = Label(self.smbios_version_frame,
                                          text=self.smbios_version_title_text,
                                          font="Courier 18", foreground="#ffff00",
                                          background="#000000",
                                          justify=LEFT, anchor=W)
        self.bios_release_frame = Frame(self.bios_frame, background="#000000")
        self.bios_release_title = Label(self.bios_release_frame,
                                        text=self.bios_release_title_text,
                                        font="Courier 18", foreground="#ffff00",
                                        background="#000000",
                                        justify=LEFT, anchor=W)
        self.cpu_load_frame = LabelFrame(self, text=self.cpu_load_frame_title,
                                         font="Courier 16", foreground="#7f7f7f",
                                         background="#000000", height="14")
        self.ram_info_frame = LabelFrame(self, text=self.ram_info_frame_title,
                                         font="Courier 16", foreground="#7f7f7f",
                                         background="#000000")
        self.module_name_frame = Frame(self.ram_info_frame, background="#000000")
        self.module_name_title = Label(self.module_name_frame,
                                       text=self.module_name_title_text,
                                       font="Courier 18", foreground="#ffff00",
                                       background="#000000",
                                       justify=LEFT, anchor=W, width="25")
        self.serial_number_frame = Frame(self.ram_info_frame, background="#000000")
        self.serial_number_title = Label(self.serial_number_frame,
                                         text=self.serial_number_title_text,
                                         font="Courier 18", foreground="#ffff00",
                                         background="#000000",
                                         justify=LEFT, anchor=W, width="25")
        self.module_size_frame = Frame(self.ram_info_frame, background="#000000")
        self.module_size_title = Label(self.module_size_frame,
                                       text=self.module_size_title_text,
                                       font="Courier 18", foreground="#ffff00",
                                       background="#000000",
                                       justify=LEFT, anchor=W, width="25")
        self.ram_type_frame = Frame(self.ram_info_frame, background="#000000")
        self.ram_type_title = Label(self.ram_type_frame,
                                    text=self.ram_type_title_text,
                                    font="Courier 18", foreground="#ffff00",
                                    background="#000000",
                                    justify=LEFT, anchor=W, width="25")
        self.ram_count_frame = Frame(self.ram_info_frame, background="#000000")
        self.ram_count_title = Label(self.ram_count_frame,
                                     text=self.ram_count_title_text,
                                     font="Courier 18", foreground="#ffff00",
                                     background="#000000",
                                     justify=LEFT, anchor=W, width="25")
        self.physical_ram_frame = LabelFrame(self, text=self.physical_ram_frame_title,
                                             font="Courier 16", foreground="#7f7f7f",
                                             background="#000000")
        self.ram_parts = [Frame(self.physical_ram_frame, background="#000000")
                          for i in range(5)]
        self.ram_total_title = Label(self.ram_parts[0], text=self.ram_total_title_text,
                                     font="Courier 18", foreground="#ffffff",
                                     background="#000000",
                                     justify=LEFT, anchor=W)
        self.ram_used_title = Label(self.ram_parts[1], text=self.ram_used_title_text,
                                    font="Courier 18", foreground="#ffffff",
                                    background="#000000",
                                    justify=LEFT, anchor=W)
        self.ram_free_title = Label(self.ram_parts[2], text=self.ram_free_title_text,
                                    font="Courier 18", foreground="#ffffff",
                                    background="#000000",
                                    justify=LEFT, anchor=W)
        self.ram_percent_title = Label(self.ram_parts[3], text=self.ram_percent_title_text,
                                       font="Courier 18", foreground="#ffffff",
                                       background="#000000",
                                       justify=LEFT, anchor=W)
        
        self.virtual_ram_frame = LabelFrame(self, text=self.virtual_ram_frame_title,
                                            font="Courier 16", foreground="#7f7f7f",
                                            background="#000000")
        self.ram_parts_2 = [Frame(self.virtual_ram_frame, background="#000000")
                            for i in range(5)]
            
        self.ram2_total_title = Label(self.ram_parts_2[0], text=self.ram_total_title_text,
                                      font="Courier 18", foreground="#ffffff",
                                      background="#000000",
                                      justify=LEFT, anchor=W)

        self.ram2_used_title = Label(self.ram_parts_2[1], text=self.ram_used_title_text,
                                     font="Courier 18", foreground="#ffffff",
                                     background="#000000",
                                     justify=LEFT, anchor=W)
        
        self.ram2_free_title = Label(self.ram_parts_2[2], text=self.ram_free_title_text,
                                     font="Courier 18", foreground="#ffffff",
                                     background="#000000",
                                     justify=LEFT, anchor=W)

        self.ram2_percent_title = Label(self.ram_parts_2[3], text=self.ram_percent_title_text,
                                        font="Courier 18", foreground="#ffffff",
                                        background="#000000",
                                        justify=LEFT, anchor=W)
        self.disk_table_frame = LabelFrame(self, text=self.disk_table_frame_title,
                                           font="Courier 16", foreground="#7f7f7f",
                                           background="#000000")
        self.headings = [Label(self.disk_table_frame, text=self.gen_title,
                               font="Courier 16", foreground="#ffff00",
                               background="#000000", width="5"),
                         Label(self.disk_table_frame, text=self.disk_total_title,
                               font="Courier 16", foreground="#ffff00",
                               background="#000000", width="12"),
                         Label(self.disk_table_frame, text=self.disk_used_title,
                               font="Courier 16", foreground="#ffff00",
                               background="#000000", width="12"),
                         Label(self.disk_table_frame, text=self.disk_free_title,
                               font="Courier 16", foreground="#ffff00",
                               background="#000000", width="12"),
                         Label(self.disk_table_frame, text=self.disk_percent_title,
                               font="Courier 16", foreground="#ffff00",
                               background="#000000", width="12"),
                         Label(self.disk_table_frame, text=self.tom_id_title,
                               font="Courier 16", foreground="#ffff00",
                               background="#000000", width="12")]
        self.configure_date_time()


    def default_set_ui(self):
        self.cpu_bar_interface()


    def record_current_positions(self):
        self.current_time_format = self.time_formats.current()
        self.func1_position = self.func1_mode.current()
        self.func2_position = self.func2_mode.current()
        self.func3_position = self.func3_mode.current()


    def reset_positions(self):
        self.time_formats.current(self.current_time_format)
        self.func1_mode.current(self.func1_position)
        self.func2_mode.current(self.func2_position)
        self.func3_mode.current(self.func3_position)


    def cancel_events(self):
        self.unbind_class("Tk", "<Enter>")
        self.unbind_class("Tk", "<Leave>")
        self.func2_mode.unbind("<<ComboboxSelected>>")
        self.func3_mode.unbind("<<ComboboxSelected>>")
        self.after_cancel(self.time_wheel)
        if self.cpu_button["background"] == "#005800":
            self.cpu_canvas.unbind("<Configure>")
            self.after_cancel(self.cpu_wheel)
        elif self.ram_button["background"] == "#005800":
            self.after_cancel(self.ram_wheel)
        elif self.disk_button["background"] == "#005800":
            self.after_cancel(self.disk_wheel)
            

    def cpu_view(self):
        self.record_current_positions()
        self.cancel_events()
        for i in self.winfo_children():
            i.destroy()
        self.main_set_ui()
        self.reset_positions()
        self.cpu_button["background"] = "#005800"
        self.ram_button["background"] = "#000000"
        self.disk_button["background"] = "#000000"
        self.cpu_button["activeforeground"] = "#ffffff"
        self.cpu_button["activebackground"] = "#005800"
        self.ram_button["activeforeground"] = "#ffffff"
        self.ram_button["activebackground"] = "#000000"
        self.disk_button["activeforeground"] = "#ffffff"
        self.disk_button["activebackground"] = "#000000"
        self.cpu_bar_interface()


    def cpu_bar_interface(self):
        self.general_info_frame.pack(side=TOP, fill=BOTH, anchor=N)
        self.brand_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.brand_title.pack(side=LEFT)
        self.brand_value = Label(self.brand_frame,
                                 text=self.cpu.cpu_brand,
                                 font="Courier 18", foreground="#ffffff",
                                 background="#000000",
                                 justify=RIGHT, anchor=E)
        self.brand_value.pack(side=RIGHT)
        self.proc_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.proc_title.pack(side=LEFT)
        self.proc_value = Label(self.proc_frame,
                                text=self.cpu.processor(),
                                font="Courier 18", foreground="#ffffff",
                                background="#000000",
                                justify=RIGHT, anchor=E)
        self.proc_value.pack(side=RIGHT)

        self.arch_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        
        self.arch_title.pack(side=LEFT)
        self.arch_value = Label(self.arch_frame, text=self.cpu.arch_string,
                                font="Courier 18", foreground="#ffffff",
                                background="#000000",
                                justify=RIGHT, anchor=E)
        self.arch_value.pack(side=RIGHT)
        self.cache_l2_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        
        self.cache_l2_title.pack(side=LEFT)
        self.cache_l2_value = Label(self.cache_l2_frame, text=self.cpu.l2_cache_size,
                                    font="Courier 18", foreground="#ffffff",
                                    background="#000000",
                                    justify=RIGHT, anchor=E)
        self.cache_l2_value.pack(side=RIGHT)

        self.cpu_min_freq_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.cpu_min_freq_title.pack(side=LEFT)
        self.cpu_min_freq_value = Label(self.cpu_min_freq_frame, text="0.00",
                                        font="Courier 18", foreground="#ffffff",
                                        background="#000000",
                                        justify=RIGHT, anchor=E)
        self.cpu_min_freq_value.pack(side=RIGHT)

        self.cpu_max_freq_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        
        self.cpu_max_freq_title.pack(side=LEFT)
        self.cpu_max_freq_value = Label(self.cpu_max_freq_frame, text="0.00",
                                        font="Courier 18", foreground="#ffffff",
                                        background="#000000",
                                        justify=RIGHT, anchor=E)
        self.cpu_max_freq_value.pack(side=RIGHT)

        self.cpu_cur_freq_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.cpu_cur_freq_title.pack(side=LEFT)
        self.cpu_cur_freq_value = Label(self.cpu_cur_freq_frame, text="0.00",
                                        font="Courier 18", foreground="#ffffff",
                                        background="#000000",
                                        justify=RIGHT, anchor=E)
        self.cpu_cur_freq_value.pack(side=RIGHT)

        self.motherboard_frame.pack(side=TOP, fill=BOTH, expand=TRUE, anchor=N)

        self.mb_name_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.mb_name_title.pack(side=LEFT)

        self.mb_name_value = Label(self.mb_name_frame,
                                   text=self.cpu.motherboard_info()["manufacturer"],
                                   font="Courier 18", foreground="#ffffff",
                                   background="#000000",
                                   justify=RIGHT, anchor=E)
        self.mb_name_value.pack(side=RIGHT)

        self.mb_model_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.mb_model_title.pack(side=LEFT)

        self.mb_model_value = Label(self.mb_model_frame,
                                    text=self.cpu.motherboard_info()["model"],
                                    font="Courier 18", foreground="#ffffff",
                                    background="#000000",
                                    justify=RIGHT, anchor=E)
        self.mb_model_value.pack(side=RIGHT)

        self.mb_serial_number_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.mb_serial_number_title.pack(side=LEFT)

        self.mb_serial_number_value = Label(self.mb_serial_number_frame,
                                            text=self.cpu.motherboard_info()["serial_number"],
                                            font="Courier 18", foreground="#ffffff",
                                            background="#000000",
                                            justify=RIGHT, anchor=E)
        self.mb_serial_number_value.pack(side=RIGHT)

        self.mb_version_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.mb_version_title.pack(side=LEFT)

        self.mb_version_value = Label(self.mb_version_frame,
                                      text=self.cpu.motherboard_info()["version"],
                                      font="Courier 18", foreground="#ffffff",
                                      background="#000000",
                                      justify=RIGHT, anchor=E)
        self.mb_version_value.pack(side=RIGHT)

        self.bios_frame.pack(side=TOP, fill=BOTH, expand=TRUE, anchor=N)
        self.bios_name_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.bios_name_title.pack(side=LEFT)
        self.bios_name_value = Label(self.bios_name_frame,
                                     text=self.cpu.bios_info()["name"],
                                     font="Courier 18", foreground="#ffffff",
                                     background="#000000",
                                     justify=RIGHT, anchor=E)
        self.bios_name_value.pack(side=RIGHT)

        self.bios_version_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.bios_version_title.pack(side=LEFT)
        self.bios_version_value = Label(self.bios_version_frame,
                                        text=self.cpu.bios_info()["bios_version"],
                                        font="Courier 18", foreground="#ffffff",
                                        background="#000000",
                                        justify=RIGHT, anchor=E)
        self.bios_version_value.pack(side=RIGHT)

        self.smbios_version_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.smbios_version_title.pack(side=LEFT)
        self.smbios_version_value = Label(self.smbios_version_frame,
                                          text=self.cpu.bios_info()["smbios_version"],
                                          font="Courier 18", foreground="#ffffff",
                                          background="#000000",
                                          justify=RIGHT, anchor=E)
        self.smbios_version_value.pack(side=RIGHT)

        self.bios_release_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        
        self.bios_release_title.pack(side=LEFT)
        self.bios_release_value = Label(self.bios_release_frame,
                                        text=self.cpu.bios_info()["release_date"],
                                        font="Courier 18", foreground="#ffffff",
                                        background="#000000",
                                        justify=RIGHT, anchor=E)
        self.bios_release_value.pack(side=RIGHT)

        self.cpu_load_frame.pack(side=LEFT, fill=X, expand=TRUE, anchor=N)

        self.cpu_canvas = Canvas(self.cpu_load_frame, background="#000000",
                                 bd="0", highlightthickness="0")
        self.cpu_scrollbar = Scrollbar(self.cpu_load_frame, orient=VERTICAL,
                                       background="#ffffff", troughcolor="#000000",
                                       activebackground="#1f1f1f", command=self.cpu_canvas.yview)
        self.cpu_canvas.configure(yscrollcommand=self.cpu_scrollbar.set)
        self.cpu_canvas.grid(row="0", column="0", sticky="nsew")
        self.cpu_scrollbar.grid(row="0", column="1", sticky="ns")
        
        self.cpu_load_frame.grid_rowconfigure(0, weight=1)
        self.cpu_load_frame.grid_columnconfigure(0, weight=1)

        self.internal_load_frame = Frame(self.cpu_canvas, background="#000000")
        self.internal_load_frame_id = self.cpu_canvas.create_window(
            (0, 0), window=self.internal_load_frame, anchor="nw")

        self.cpu_canvas.bind("<Configure>", self._scroll_cpu)

        self.cpu_frames = [Frame(self.internal_load_frame, background="#000000")
                           for i in range(self.cpu.cpu_count)]
        self.cpu_titles = [Label(self.cpu_frames[i], text=f"{i+1}",
                                 font="Courier 18", foreground="#ffffff",
                                 background="#000000", width="4")
                           for i in range(len(self.cpu_frames))]
        self.cpu_bars = [ttk.Progressbar(self.cpu_frames[i], length=100,
                                         style="Horizontal.TProgressbar")
                         for i in range(len(self.cpu_frames))]
        self.cpu_values = [Label(self.cpu_frames[i], text=f"{self.core_title} {i+1}",
                                 font="Courier 18", foreground="#00ff00",
                                 background="#000000", width="7")
                           for i in range(len(self.cpu_frames))]

        for i in self.cpu_frames:
            i.pack(side=TOP, fill=X, expand=TRUE)

        for i in self.cpu_titles:
            i.pack(side=LEFT)

        for i in self.cpu_bars:
            i.pack(side=LEFT, fill=X, expand=TRUE)

        for i in self.cpu_values:
            i.pack(side=LEFT)
            
        self.configure_cpu_bar()


    def _scroll_cpu(self, event):
        self.cpu_canvas.itemconfig(self.internal_load_frame_id, width=event.width)
        self.cpu_canvas.configure(scrollregion=self.cpu_canvas.bbox("all"))


    def ram_view(self):
        self.record_current_positions()
        self.cancel_events()
        for i in self.winfo_children():
            i.destroy()
        self.main_set_ui()
        self.cpu_button["background"] = "#000000"
        self.ram_button["background"] = "#005800"
        self.disk_button["background"] = "#000000"
        self.reset_positions()
        self.cpu_button["activeforeground"] = "#ffffff"
        self.cpu_button["activebackground"] = "#000000"
        self.ram_button["activeforeground"] = "#ffffff"
        self.ram_button["activebackground"] = "#005800"
        self.disk_button["activeforeground"] = "#ffffff"
        self.disk_button["activebackground"] = "#000000"
        self.ram_bar_interface()


    def ram_bar_interface(self):
        self.ram_info_frame.pack(side=TOP, fill=BOTH, expand=TRUE, anchor=N)
        
        self.module_name_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)

        self.module_name_title.pack(side=LEFT)

        self.module_name_value = Label(self.module_name_frame,
                                       text=self.cpu.ram_info()["module_name"],
                                       font="Courier 18", foreground="#ffffff",
                                       background="#000000",
                                       justify=RIGHT, anchor=E)
        self.module_name_value.pack(side=RIGHT)

        self.serial_number_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.serial_number_title.pack(side=LEFT)

        self.serial_number_value = Label(self.serial_number_frame,
                                         text=self.cpu.ram_info()["serial_number"],
                                         font="Courier 18", foreground="#ffffff",
                                         background="#000000",
                                         justify=RIGHT, anchor=E)
        self.serial_number_value.pack(side=RIGHT)
        
        self.module_size_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.module_size_title.pack(side=LEFT)

        self.module_size_value = Label(self.module_size_frame,
                                       text=f"{self.cpu.ram_info()['capacity_gb']:.1f}",
                                       font="Courier 18", foreground="#ffffff",
                                       background="#000000",
                                       justify=RIGHT, anchor=E)
        self.module_size_value.pack(side=RIGHT)

        self.ram_type_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.ram_type_title.pack(side=LEFT)

        self.ram_type_value = Label(self.ram_type_frame,
                                    text=self.cpu.ram_info()['type'],
                                    font="Courier 18", foreground="#ffffff",
                                    background="#000000",
                                    justify=RIGHT, anchor=E)
        self.ram_type_value.pack(side=RIGHT)

        self.ram_count_frame.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        self.ram_count_title.pack(side=LEFT)

        self.ram_count_value = Label(self.ram_count_frame,
                                    text=self.cpu.ram_info()['count'],
                                    font="Courier 18", foreground="#ffffff",
                                    background="#000000",
                                    justify=RIGHT, anchor=E)
        self.ram_count_value.pack(side=RIGHT)
        
        self.physical_ram_frame.pack(side=TOP, fill=BOTH, expand=TRUE, anchor=N)

        for i in self.ram_parts:
            i.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        
        self.ram_total_title.pack(side=LEFT)

        self.ram_used_title.pack(side=LEFT)

        self.ram_free_title.pack(side=LEFT)

        self.ram_percent_title.pack(side=LEFT)

        self.ram_values = [Label(self.ram_parts[i], text='',
                                 font="Courier 18", foreground="#00ff00",
                                 background="#000000",
                                 justify=RIGHT, anchor=E, width="11")
                           for i in range(4)]

        self.physical_ram_bar = ttk.Progressbar(self.ram_parts[4],
                                                orient=HORIZONTAL, length='100',
                                                style="Horizontal.TProgressbar")
        for i in self.ram_values:
            i.pack(side=RIGHT)

        self.physical_ram_bar.pack(fill=BOTH, anchor=N)

        self.virtual_ram_frame.pack(side=TOP, fill=BOTH, expand=TRUE, anchor=N)
        
        for i in self.ram_parts_2:
            i.pack(side=TOP, fill=X, expand=TRUE, anchor=N)
        
        self.ram2_total_title.pack(side=LEFT)
        self.ram2_used_title.pack(side=LEFT)
        self.ram2_free_title.pack(side=LEFT)
        self.ram2_percent_title.pack(side=LEFT)

        self.ram2_values = [Label(self.ram_parts_2[i], text='',
                                  font="Courier 18", foreground="#00ff00",
                                  background="#000000",
                                  justify=RIGHT, anchor=E, width="11")
                            for i in range(4)]
        self.virtual_ram_bar = ttk.Progressbar(self.ram_parts_2[4],
                                               orient=HORIZONTAL, length='100',
                                               style="Horizontal.TProgressbar")
        for i in self.ram2_values:
            i.pack(side=RIGHT)

        self.virtual_ram_bar.pack(fill=BOTH, anchor=N, expand=TRUE)
        self.void_canvas = Canvas(self, background="#000000", bd="0", highlightthickness="0",
                                  height="450")
        self.void_canvas.pack(fill=BOTH, expand=TRUE, anchor=N)
        self.configure_ram_bar()


    def disk_view(self):
        self.record_current_positions()
        self.cancel_events()
        for i in self.winfo_children():
            i.destroy()
        self.main_set_ui()
        self.cpu_button["background"] = "#000000"
        self.ram_button["background"] = "#000000"
        self.disk_button["background"] = "#005800"
        self.reset_positions()
        self.cpu_button["activeforeground"] = "#ffffff"
        self.cpu_button["activebackground"] = "#000000"
        self.ram_button["activeforeground"] = "#ffffff"
        self.ram_button["activebackground"] = "#000000"
        self.disk_button["activeforeground"] = "#ffffff"
        self.disk_button["activebackground"] = "#005800"
        self.disk_bar_interface()


    def disk_bar_interface(self):
        self.disk_table_frame.pack(fill=BOTH, anchor=N, expand=TRUE)
        
        for i in range(len(self.headings)):
            self.headings[i].grid(row="0", column=i, sticky="nsew")

        self.disk_names = [Label(self.disk_table_frame, text=i,
                                 font="Courier 20", foreground="#ffffff",
                                 background="#000000")
                           for i in self.cpu.browse_disks()]
        for level, name in enumerate(self.disk_names, start=1):
            name.grid(row=level, column="0", sticky="nsew")

        self.disk_totals = [Label(self.disk_table_frame, text="None",
                                  font="Courier 20", foreground="#ffffff",
                                  background="#000000")
                            for i in self.cpu.browse_disks()]
        for level, name in enumerate(self.disk_totals, start=1):
            name.grid(row=level, column="1", sticky="nsew")

        self.disk_uses = [Label(self.disk_table_frame, text="None",
                                font="Courier 20", foreground="#ffffff",
                                background="#000000")
                          for i in self.cpu.browse_disks()]
        for level, name in enumerate(self.disk_uses, start=1):
            name.grid(row=level, column="2", sticky="nsew")

        self.disk_frees = [Label(self.disk_table_frame, text="None",
                                 font="Courier 20", foreground="#ffffff",
                                 background="#000000")
                           for i in self.cpu.browse_disks()]
        for level, name in enumerate(self.disk_frees, start=1):
            name.grid(row=level, column="3", sticky="nsew")

        self.disk_percents = [Label(self.disk_table_frame, text="None",
                                    font="Courier 20", foreground="#ffffff",
                                    background="#000000")
                              for i in self.cpu.browse_disks()]
        for level, name in enumerate(self.disk_percents, start=1):
            name.grid(row=level, column="4", sticky="nsew")

        self.disk_volumes = [Label(self.disk_table_frame, text=i,
                                   font="Courier 20", foreground="#ffffff",
                                   background="#000000")
                             for i in self.cpu.browse_disk_volumes()]
        for level, name in enumerate(self.disk_volumes, start=1):
            name.grid(row=level, column="5", sticky="nsew")

        self.void_canvas_2 = Canvas(self, background="#000000", bd="0",
                                    highlightthickness="0",
                                    height="800")
        self.void_canvas_2.pack(fill=BOTH, expand=TRUE, anchor=N)

        self.configure_disk_bar()
            
            

    def enter_mouse(self, event):
        if self.func1_mode.current() == 0 or self.func1_mode.current() == 1:
            self.geometry('926x1050')


    def leave_mouse(self, event):
        if self.func1_mode.current() == 0:
            self.geometry("926x1")


    def movement(self, event):
        if bool(self.wm_overrideredirect()) is True:
            self.overrideredirect(False)
        else:
            self.overrideredirect(True)


    def configure_date_time(self):
        self.current_time = time.localtime()
        self.year = f"{self.current_time.tm_year:04d}"
        self.month = f"{self.current_time.tm_mon:02d}"
        self.day = f"{self.current_time.tm_mday:02d}"
        self.hours = f"{self.current_time.tm_hour:02d}"
        self.minutes = f"{self.current_time.tm_min:02d}"
        self.seconds = f"{self.current_time.tm_sec:02d}"
        self.timp = f"{self.day}-{self.month}-{self.year} \
{self.hours}:{self.minutes}:{self.seconds}"
        if self.time_formats.current() == 0:
            hours_ = f"{int(self.hours) % 12:02d}" if self.hours not \
                     in ["00", "12"] else "12"
            if 0 <= int(self.hours) < 12:
                self.hours = hours_
                self.timp = f"{self.day}-{self.month}-{self.year} \
{self.hours}:{self.minutes}:{self.seconds} AM"
            elif 12 <= int(self.hours) < 24:
                self.hours = hours_
                self.timp = f"{self.day}-{self.month}-{self.year} \
{self.hours}:{self.minutes}:{self.seconds} PM"
        else:
            self.timp = f"{self.day}-{self.month}-{self.year} \
{self.hours}:{self.minutes}:{self.seconds}"
        self.date_time_label["text"] = self.timp
        self.time_wheel = self.after(1, self.configure_date_time)


    def configure_cpu_bar(self):
        s = self.cpu.cpu_frequency()
        minimum = f"{s['minimum']:.2f}".split(".")
        minimum[0] = f"{int(minimum[0]):,}"
        minimum = '.'.join(minimum)

        maximum = f"{s['maximum']:.2f}".split(".")
        maximum[0] = f"{int(maximum[0]):,}"
        maximum = '.'.join(maximum)

        current = f"{s['current']:.2f}".split(".")
        current[0] = f"{int(current[0]):,}"
        current = '.'.join(current)

        self.cpu_min_freq_value["text"] = minimum
        self.cpu_max_freq_value["text"] = maximum
        self.cpu_cur_freq_value["text"] = current

        p = self.cpu.cpu_stats()
        for i in range(len(p)):
            self.cpu_values[i]["text"] = f"{p[i]:.2f}%".zfill(7)
            self.cpu_bars[i]["value"] = p[i]
        
        self.cpu_wheel = self.after(750, self.configure_cpu_bar)


    def configure_ram_bar(self):
        stats = self.cpu.physical_ram_stats()
        
        total = f"{float(stats['total']) / 1024 / 1024:.2f}".split('.')
        total[0] = f"{int(total[0]):,}"
        total = '.'.join(total)

        used = f"{float(stats['used']) / 1024 / 1024:.2f}".split('.')
        used[0] = f"{int(used[0]):,}"
        used = '.'.join(used)

        free = f"{float(stats['free']) / 1024 / 1024:.2f}".split('.')
        free[0] = f"{int(free[0]):,}"
        free = '.'.join(free)

        percent = f"{float(stats['percent']):.2f}"
        
        self.ram_values[0]["text"] = total
        self.ram_values[1]["text"] = used
        self.ram_values[2]["text"] = free
        self.ram_values[3]["text"] = percent
        self.physical_ram_bar["value"] = stats["percent"]

        stats2 = self.cpu.virtual_ram_stats()
        
        total2 = f"{float(stats2['total']) / 1024 / 1024:.2f}".split('.')
        total2[0] = f"{int(total2[0]):,}"
        total2 = '.'.join(total2)

        used2 = f"{float(stats2['used']) / 1024 / 1024:.2f}".split('.')
        used2[0] = f"{int(used2[0]):,}"
        used2 = '.'.join(used2)

        free2 = f"{float(stats2['free']) / 1024 / 1024:.2f}".split('.')
        free2[0] = f"{int(free2[0]):,}"
        free2 = '.'.join(free2)

        percent2 = f"{float(stats2['percent']):.2f}"
        
        self.ram2_values[0]["text"] = total2
        self.ram2_values[1]["text"] = used2
        self.ram2_values[2]["text"] = free2
        self.ram2_values[3]["text"] = percent2
        self.virtual_ram_bar["value"] = stats2["percent"]
        
        self.ram_wheel = self.after(750, self.configure_ram_bar)


    def configure_disk_bar(self):
        for i in range(len(self.disk_names)):
            s = pt.disk_usage(f"{self.disk_names[i]['text']}:\\")
            
            total = f"{s.total/1024/1024/1024:.2f}".split(".")
            total[0] = f"{int(total[0]):,}"
            total = ".".join(total)
            self.disk_totals[i]["text"] = total

            used = f"{s.used/1024/1024/1024:.2f}".split(".")
            used[0] = f"{int(used[0]):,}"
            used = ".".join(used)
            self.disk_uses[i]["text"] = used

            free = f"{s.free/1024/1024/1024:.2f}".split(".")
            free[0] = f"{int(free[0]):,}"
            free = ".".join(free)
            self.disk_frees[i]["text"] = free

            percent = f"{s.percent:.2f}"
            self.disk_percents[i]["text"] = percent
        self.disk_wheel = self.after(750, self.configure_disk_bar)


    def change_language(self, event):
        self.record_current_positions()
        if self.func2_mode.current() == 0:  # English
            self.application_title = "CPU, RAM, Disks monitor bar"
            self.date_time_frame_title = "DATE AND TIME"
            self.exit_button_title = "Exit"
            self.format_lab_title = "Time Format"
            self.quick_functions_title = "QUICK FUNCTIONS"
            self.func1_lab_title = "Display Mode"
            self.func2_lab_title = "Language"
            self.func3_lab_title = "Moving"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Disks"
            self.general_info_frame_title = "GENERAL INFO"
            self.brand_title_text = "Name"
            self.arch_title_text = "Architecture Type"
            self.proc_title_text = "Processor"
            self.cache_l2_title_text = "L2 Data Cache, KB/core"
            self.cpu_min_freq_title_text = "Min. Frequency, MHz"
            self.cpu_max_freq_title_text = "Max. Frequency, MHz"
            self.cpu_cur_freq_title_text = "Cur. Frequency, MHz"
            self.cpu_load_frame_title = "CPU CORE LOADING"
            self.core_title = "Core"
            self.bios_frame_title = "ABOUT BIOS"
            self.bios_version_title_text = "BIOS Version"
            self.bios_name_title_text = "Name"
            self.smbios_version_title_text = "SMBIOS Version"
            self.bios_release_title_text = "Release Date"
            self.ram_info_frame_title = "GENERAL INFO"
            self.module_name_title_text = "Name"
            self.serial_number_title_text = "Serial Number"
            self.module_size_title_text = "Capacity, GB"
            self.ram_type_title_text = "Memory Type"
            self.ram_count_title_text = "Number of Slots"
            self.motherboard_frame_title = "ABOUT MOTHERBOARD"
            self.mb_name_title_text = "Name"
            self.mb_model_title_text = "Model"
            self.mb_serial_number_title_text = "Serial Number"
            self.mb_version_title_text = "Version"
            self.physical_ram_frame_title = "PHYSICAL RAM USAGE STATISTICS"
            self.virtual_ram_frame_title = "VIRTUAL RAM USAGE STATISTICS (SWAP FILE)"
            self.ram_total_title_text = "Total, MB"
            self.ram_used_title_text = "Used, MB"
            self.ram_free_title_text = "Free, MB"
            self.ram_percent_title_text = "Percent"
            self.disk_table_frame_title = "DISKS USAGE STATISTICS"
            self.gen_title = "Name"
            self.disk_total_title = "Total, GB"
            self.disk_used_title = "Used, GB"
            self.disk_free_title = "Free, GB"
            self.disk_percent_title = "Percent"
            self.tom_id_title = "Volume ID"
            self.time_types = ["12 h", "24 h"]
            self.display_modes = ["Hide", "Don't hide"]
            self.moving_options = ["Yes", "No"]

        elif self.func2_mode.current() == 1:  # german
            self.application_title = "CPU, RAM, Festplatten-Überwachungsleiste"
            self.date_time_frame_title = "DATUM UND UHRZEIT"
            self.exit_button_title = "Ausfahrt"
            self.format_lab_title = "Zeitformat"
            self.quick_functions_title = "SCHNELLE FUNKTIONEN"
            self.func1_lab_title = "Anzeigemodus"
            self.func2_lab_title = "Sprachlich"
            self.func3_lab_title = "Bewegen"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Scheiben"
            self.general_info_frame_title = "ALLGEMEINE INFORMATIONEN"
            self.brand_title_text = "Name"
            self.arch_title_text = "Architekturtyp"
            self.proc_title_text = "Prozessor"
            self.cache_l2_title_text = "L2-Datencache, KB/Kern"
            self.cpu_min_freq_title_text = "Min. Frequenz, MHz"
            self.cpu_max_freq_title_text = "Max. Frequenz, MHz"
            self.cpu_cur_freq_title_text = "Akt. Frequenz, MHz"
            self.cpu_load_frame_title = "CPU-KERN LADEN"
            self.core_title = "Kern"
            self.bios_frame_title = "ÜBER BIOS"
            self.bios_version_title_text = "BIOS-Version"
            self.bios_name_title_text = "Name"
            self.smbios_version_title_text = "SMBIOS-Version"
            self.bios_release_title_text = "BIOS-Version"
            self.ram_info_frame_title = "ALLGEMEINE INFORMATIONEN"
            self.module_name_title_text = "Name"
            self.serial_number_title_text = "Seriennummer"
            self.module_size_title_text = "Kapazität, GB"
            self.ram_type_title_text = "Speichertypen"
            self.ram_count_title_text = "Anzahl der Steckplätze"
            self.motherboard_frame_title = "ÜBER MOTHERBOARD"
            self.mb_name_title_text = "Name"
            self.mb_model_title_text = "Modell"
            self.mb_serial_number_title_text = "Seriennummer"
            self.mb_version_title_text = "Version"
            self.physical_ram_frame_title = "STATISTIKEN ZUR PHYSISCHEN RAM-NUTZUNG"
            self.virtual_ram_frame_title = "STATISTIKEN ZUR NUTZUNG DES VIRTUELLEN RAM \
(AUSLAGERUNGSDATEI)"
            self.ram_total_title_text = "Gesamt, MB"
            self.ram_used_title_text = "Gebraucht, MB"
            self.ram_free_title_text = "Kostenlos, MB"
            self.ram_percent_title_text = "Prozent"
            self.disk_table_frame_title = "STATISTIKEN ZUR FESTPLATTENNUTZUNG"
            self.gen_title = "Name"
            self.disk_total_title = "Gesamt, MB"
            self.disk_used_title = "Gebr., MB"
            self.disk_free_title = "Kost., MB"
            self.disk_percent_title = "Prozent"
            self.tom_id_title = "Datentr.-ID"
            self.time_types = ["12 h", "24 h"]
            self.display_modes = ["Verstecken", "Nicht verst."]
            self.moving_options = ["Ja", "Nein"]

        elif self.func2_mode.current() == 2:  # french
            self.application_title = "Barre de moniteur CPU, RAM, disques"
            self.date_time_frame_title = "DATE ET HEURE"
            self.exit_button_title = "Sortie"
            self.format_lab_title = "Format de l'heure"
            self.quick_functions_title = "FONCTIONS RAPIDES"
            self.func1_lab_title = "Mode d'affichage"
            self.func2_lab_title = "Langue"
            self.func3_lab_title = "Déménagement"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Disques"
            self.general_info_frame_title = "INFORMATIONS GÉNÉRALES"
            self.brand_title_text = "Nom"
            self.arch_title_text = "Type d'architecture"
            self.proc_title_text = "Processeur"
            self.cache_l2_title_text = "Cache de donn. L2, KB/cœur"
            self.cpu_min_freq_title_text = "Min. Fréquence, MHz"
            self.cpu_max_freq_title_text = "Max. Fréquence, MHz"
            self.cpu_cur_freq_title_text = "Fréquence act., MHz"
            self.cpu_load_frame_title = "CHARGEMENT DU CŒUR DU CPU"
            self.core_title = "Cœur"
            self.bios_frame_title = "À PROPOS DU BIOS"
            self.bios_version_title_text = "Version du BIOS"
            self.bios_name_title_text = "Nom"
            self.smbios_version_title_text = "Version de SMBIOS"
            self.bios_release_title_text = "Date de Sortie"
            self.ram_info_frame_title = "INFORMATIONS GÉNÉRALES"
            self.module_name_title_text = "Nom"
            self.serial_number_title_text = "Numéro de Série"
            self.module_size_title_text = "Capacité, GB"
            self.ram_type_title_text = "Type de mémoire"
            self.ram_count_title_text = "Nombre d'Emplacements"
            self.motherboard_frame_title = "À PROPOS DE LA CARTE MÈRE"
            self.mb_name_title_text = "Nom"
            self.mb_model_title_text = "Modèle"
            self.mb_serial_number_title_text = "Numéro de Série"
            self.mb_version_title_text = "Version"
            self.physical_ram_frame_title = "STATISTIQUES D'UTILISATION DE LA RAM \
PHYSIQUE"
            self.virtual_ram_frame_title = "STATISTIQUES D'UTILISATION DE LA RAM \
VIRTUELLE (FICHIER D'ÉCHANGE)"
            self.ram_total_title_text = "Total, MB"
            self.ram_used_title_text = "Utilisé, MB"
            self.ram_free_title_text = "Gratuit, MB"
            self.ram_percent_title_text = "Pourcentage"
            self.disk_table_frame_title = "STATISTIQUES D'UTILISATION DES DISQUES"
            self.gen_title = "Nom"
            self.disk_total_title = "Total, GB"
            self.disk_used_title = "Util., GB"
            self.disk_free_title = "Gratuit, GB"
            self.disk_percent_title = "Pourcent."
            self.tom_id_title = "ID du Vol."
            self.time_types = ["12 h", "24 h"]
            self.display_modes = ["Cacher", "Ne pas cacher"]
            self.moving_options = ["Oui", "Non"]

        elif self.func2_mode.current() == 3:  # spanish
            self.application_title = "Barra de monitor de CPU, RAM, discos"
            self.date_time_frame_title = "FECHA Y HORA"
            self.exit_button_title = "Salida"
            self.format_lab_title = "Formato de Hora"
            self.quick_functions_title = "FUNCIONES RÁPIDAS"
            self.func1_lab_title = "Modo de Visualización"
            self.func2_lab_title = "Idioma"
            self.func3_lab_title = "Mudanza"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Discos"
            self.general_info_frame_title = "INFORMACIÓN GENERAL"
            self.brand_title_text = "Nombre"
            self.arch_title_text = "Tipo de Arquitectura"
            self.proc_title_text = "Procesador"
            self.cache_l2_title_text = "Caché de datos L2, KB/núcleo"
            self.cpu_min_freq_title_text = "Frecuencia min., MHz"
            self.cpu_max_freq_title_text = "Frecuencia max., MHz"
            self.cpu_cur_freq_title_text = "Frecuencia act., MHz"
            self.cpu_load_frame_title = "CARGA DEL NÚCLEO DE LA CPU"
            self.core_title = "Núcleo"
            self.bios_frame_title = "ACERCA DE BIOS"
            self.bios_version_title_text = "Versión de BIOS"
            self.bios_name_title_text = "Nombre"
            self.smbios_version_title_text = "Versión SMBIOS"
            self.bios_release_title_text = "Fecha de Lanzamiento"
            self.ram_info_frame_title = "INFORMACIÓN GENERAL"
            self.module_name_title_text = "Nombre"
            self.serial_number_title_text = "Número de Serie"
            self.module_size_title_text = "Capacidad, GB"
            self.ram_type_title_text = "Tipo de Memoria"
            self.ram_count_title_text = "Número de Ranuras"
            self.motherboard_frame_title = "ACERCA DE MOTHERBOARD"
            self.mb_name_title_text = "Nombre"
            self.mb_model_title_text = "Modelo"
            self.mb_serial_number_title_text = "Número de Serie"
            self.mb_version_title_text = "Versión"
            self.physical_ram_frame_title = "ESTADÍSTICAS DE USO DE RAM FÍSICA"
            self.virtual_ram_frame_title = "ESTADÍSTICAS DE USO DE RAM VIRTUAL \
(ARCHIVO DE INTERCAMBIO)"
            self.ram_total_title_text = "Total, MB"
            self.ram_used_title_text = "Usado, MB"
            self.ram_free_title_text = "Gratis, MB"
            self.ram_percent_title_text = "Porcentaje"
            self.disk_table_frame_title = "ESTADÍSTICAS DE USO DE DISCOS"
            self.gen_title = "Nom."
            self.disk_total_title = "Total, GB"
            self.disk_used_title = "Usado, GB"
            self.disk_free_title = "Gratis, GB"
            self.disk_percent_title = "Porcent."
            self.tom_id_title = "ID de Vol."
            self.time_types = ["12 h", "24 h"]
            self.display_modes = ["Ocultar", "No ocultar"]
            self.moving_options = ["Sí", "No"]
            
        elif self.func2_mode.current() == 4:  # italian
            self.application_title = "CPU, RAM, Dischi monitor bar"
            self.date_time_frame_title = "DATA E ORA"
            self.exit_button_title = "Uscita"
            self.format_lab_title = "Formato orario"
            self.quick_functions_title = "FUNZIONI RAPIDE"
            self.func1_lab_title = "Modalità di visualizzazione"
            self.func2_lab_title = "Lingua"
            self.func3_lab_title = "Movimento"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Disco"
            self.general_info_frame_title = "INFORMAZIONI GENERALI"
            self.brand_title_text = "Nome"
            self.arch_title_text = "Tipo di architettura"
            self.proc_title_text = "Processore"
            self.cache_l2_title_text = "Cache dati L2, KB/core"
            self.cpu_min_freq_title_text = "Min. Frequenza, MHz"
            self.cpu_max_freq_title_text = "Max. Frequenza, MHz"
            self.cpu_cur_freq_title_text = "Frequenza cor., MHz"
            self.cpu_load_frame_title = "CARICAMENTO DEL CORE DELLA CPU"
            self.core_title = "Core"
            self.bios_frame_title = "INFORMAZIONI SUL BIOS"
            self.bios_version_title_text = "Versione del BIOS"
            self.bios_name_title_text = "Nome"
            self.smbios_version_title_text = "Versione SMBIOS"
            self.bios_release_title_text = "Data di rilascio"
            self.ram_info_frame_title = "INFORMAZIONI GENERALI"
            self.module_name_title_text = "Nome"
            self.serial_number_title_text = "Numero di serie"
            self.module_size_title_text = "Capacità, GB"
            self.ram_type_title_text = "Tipo de memoria"
            self.ram_count_title_text = "Numero di slot"
            self.motherboard_frame_title = "CIRCA LA SCHEDA MADRE"
            self.mb_name_title_text = "Nome"
            self.mb_model_title_text = "Modello"
            self.mb_serial_number_title_text = "Numero di serie"
            self.mb_version_title_text = "Versione"
            self.physical_ram_frame_title = "STATISTICHE SULL'UTILIZZO DELLA RAM FISICA"
            self.virtual_ram_frame_title = "STATISTICHE SULL'UTILIZZO DELLA RAM \
VIRTUALE (FILE DI SWAP)"
            self.ram_total_title_text = "Totale, MB"
            self.ram_used_title_text = "Usato, MB"
            self.ram_free_title_text = "Libero, MB"
            self.ram_percent_title_text = "Percento"
            self.disk_table_frame_title = "STATISTICHE SULL'UTILIZZO DEI DISCHI"
            self.gen_title = "Nome"
            self.disk_total_title = "Totale, GB"
            self.disk_used_title = "Usato, GB"
            self.disk_free_title = "Libero, GB"
            self.disk_percent_title = "Percento"
            self.tom_id_title = "ID volume"
            self.time_types = ["12 ore", "24 ore"]
            self.display_modes = ["Nascondi", "Non nasc."]
            self.moving_options = ["Si", "No"]

        elif self.func2_mode.current() == 5:  # romanian
            self.application_title = "Bara de monitorizare CPU, RAM, discuri"
            self.date_time_frame_title = "DATA ȘI ORA"
            self.exit_button_title = "Ieșire"
            self.format_lab_title = "Formatul de Timp"
            self.quick_functions_title = "FUNCȚII RAPIDE"
            self.func1_lab_title = "Mod de Afișare"
            self.func2_lab_title = "Limbă"
            self.func3_lab_title = "Mutare"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Discuri"
            self.general_info_frame_title = "INFORMAȚII GENERALE"
            self.brand_title_text = "Nume"
            self.arch_title_text = "Tipul Arhitecturii"
            self.proc_title_text = "Procesor"
            self.cache_l2_title_text = "Cache de Date L2, KB/nucleu"
            self.cpu_min_freq_title_text = "Frecvența min., MHz"
            self.cpu_max_freq_title_text = "Frecvența max., MHz"
            self.cpu_cur_freq_title_text = "Frecvența cur., MHz"
            self.cpu_load_frame_title = "ÎNCĂRCAREA NUCLEULUI PROCESORULUI"
            self.core_title = "Miez"
            self.bios_frame_title = "DESPRE BIOS"
            self.bios_version_title_text = "Versiunea BIOS"
            self.bios_name_title_text = "Nume"
            self.smbios_version_title_text = "Versiunea SMBIOS"
            self.bios_release_title_text = "Data Lansării"
            self.ram_info_frame_title = "INFORMAȚII GENERALE"
            self.module_name_title_text = "Nume"
            self.serial_number_title_text = "Număr de Serie"
            self.module_size_title_text = "Capacitate, GB"
            self.ram_type_title_text = "Tip de Memorie"
            self.ram_count_title_text = "Numărul de Sloturi"
            self.motherboard_frame_title = "DESPRE PLACA DE BAZA"
            self.mb_name_title_text = "Nume"
            self.mb_model_title_text = "Model"
            self.mb_serial_number_title_text = "Număr de Serie"
            self.mb_version_title_text = "Versiune"
            self.physical_ram_frame_title = "STATISTICI DE UTILIZARE A RAM-ULUI FIZICE"
            self.virtual_ram_frame_title = "STATISTICI DE UTILIZARE A RAM-ULUI \
VIRTUAL (FIȘIER SWAP)"
            self.ram_total_title_text = "Total, MB"
            self.ram_used_title_text = "Folosit, MB"
            self.ram_free_title_text = "Gratuit, MB"
            self.ram_percent_title_text = "Procent"
            self.disk_table_frame_title = "STATISTICI DE UTILIZARE DISCURILOR"
            self.gen_title = "Nume"
            self.disk_total_title = "Total, GB"
            self.disk_used_title = "Folosit, GB"
            self.disk_free_title = "Gratuit, GB"
            self.disk_percent_title = "Procent"
            self.tom_id_title = "ID Volum"
            self.time_types = ["12 ore", "24 ore"]
            self.display_modes = ["Ascunde", "Nu ascunde"]
            self.moving_options = ["Da", "Nu"]

        elif self.func2_mode.current() == 6:  # belarusian
            self.application_title = "Панэль маніторынгу працэсара, аператыўнай памяці, дыскаў"
            self.date_time_frame_title = "ДАТА І ЧАС"
            self.exit_button_title = "Выхад"
            self.format_lab_title = "Фармат часу"
            self.quick_functions_title = "ХУТКІЯ ФУНКЦЫІ"
            self.func1_lab_title = "Рэжым адлюстравання"
            self.func2_lab_title = "Мова"
            self.func3_lab_title = "Рух"
            self.cpu_button_title = "Працэсар"
            self.ram_button_title = "Аператыўная памяць"
            self.disk_button_title = "Дыскі"
            self.general_info_frame_title = "АГУЛЬНАЯ ІНФАРМАЦЫЯ"
            self.brand_title_text = "Імя"
            self.arch_title_text = "Тып архітэктуры"
            self.proc_title_text = "Працэсар"
            self.cache_l2_title_text = "Кэш дадзеных L2, КБ/ядро"
            self.cpu_min_freq_title_text = "Мін. частата, МГц"
            self.cpu_max_freq_title_text = "Макс. частата, МГц"
            self.cpu_cur_freq_title_text = "Бягучая частата, МГц"
            self.cpu_load_frame_title = "ЗАГРУЗКА ЯДРАЎ ПРАЦЭСАРА"
            self.core_title = "Ядро"
            self.bios_frame_title = "АБ BIOS"
            self.bios_version_title_text = "Версія BIOS"
            self.bios_name_title_text = "Імя"
            self.smbios_version_title_text = "Версія SMBIOS"
            self.bios_release_title_text = "Дата выпуску"
            self.ram_info_frame_title = "АГУЛЬНАЯ ІНФАРМАЦЫЯ"
            self.module_name_title_text = "Імя"
            self.serial_number_title_text = "Серыйны нумар"
            self.module_size_title_text = "Аб'ём, ГБ"
            self.ram_type_title_text = "Тып памяці"
            self.ram_count_title_text = "Колькасць слотаў"
            self.motherboard_frame_title = "Інфармацыя аб матчынай плаце".upper()
            self.mb_name_title_text = "Імя"
            self.mb_model_title_text = "Мадэль"
            self.mb_serial_number_title_text = "Серыйны нумар"
            self.mb_version_title_text = "Версія"
            self.physical_ram_frame_title = "СТАТЫСТЫКА ВЫКАРЫСТАННЯ ФІЗІЧНАЙ \
АПЕРАТЫЎНАЙ ПАМЯЦІ"
            self.virtual_ram_frame_title = "СТАТЫСТЫКА ВЫКАРЫСТАННЯ ВІРТ. \
АПЕР. ПАМЯЦІ (ФАЙЛ ПАДПАМПОЎКІ)"
            self.ram_total_title_text = "Усяго, МБ"
            self.ram_used_title_text = "Выкарыстана, МБ"
            self.ram_free_title_text = "Свабодна, МБ"
            self.ram_percent_title_text = "Адсотак"
            self.disk_table_frame_title = "СТАТЫСТЫКА ВЫКАРЫСТАННЯ ДЫСКАЎ"
            self.gen_title = "Імя"
            self.disk_total_title = "Усяго, ГБ"
            self.disk_used_title = "Выкар., ГБ"
            self.disk_free_title = "Сваб., ГБ"
            self.disk_percent_title = "Адсотак"
            self.tom_id_title = "ID тома"
            self.time_types = ["12 ч", "24 ч"]
            self.display_modes = ["Хаваць", "Не хаваць"]
            self.moving_options = ["Так", "Не"]

        elif self.func2_mode.current() == 7:  # bulgarian
            self.application_title = "Монитор на процесор, RAM, дискове"
            self.date_time_frame_title = "ДАТА И ЧАС"
            self.exit_button_title = "Изход"
            self.format_lab_title = "Формат на времето"
            self.quick_functions_title = "БЪРЗИ ФУНКЦИИ"
            self.func1_lab_title = "Режим дисплея"
            self.func2_lab_title = "Език"
            self.func3_lab_title = "Преместване"
            self.cpu_button_title = "Процесор"
            self.ram_button_title = "Оперативна памет"
            self.disk_button_title = "Дискове"
            self.general_info_frame_title = "ОБЩА ИНФОРМАЦИЯ"
            self.brand_title_text = "Име"
            self.arch_title_text = "Тип архитектура"
            self.proc_title_text = "Процесор"
            self.cache_l2_title_text = "Кеш за данните L2, КБ/ядро"
            self.cpu_min_freq_title_text = "Мин. честота, МХц"
            self.cpu_max_freq_title_text = "Макс. честота, МХц"
            self.cpu_cur_freq_title_text = "Акт. честота, МХц"
            self.cpu_load_frame_title = "ЗАРЕЖДАНЕ НА ПРОЦЕСОРНИТЕ ЯДРА"
            self.core_title = "Ядро"
            self.bios_frame_title = "ЗА BIOS"
            self.bios_version_title_text = "BIOS версия"
            self.bios_name_title_text = "Име"
            self.smbios_version_title_text = "SMBIOS версия"
            self.bios_release_title_text = "Дата на издаване"
            self.ram_info_frame_title = "ОБЩА ИНФОРМАЦИЯ"
            self.module_name_title_text = "Име"
            self.serial_number_title_text = "Сериен номер"
            self.module_size_title_text = "Капацитет, ГБ"
            self.ram_type_title_text = "Тип памет"
            self.ram_count_title_text = "Брой слотове"
            self.motherboard_frame_title = "ЗА ДЪННАТА ПЛАТКА"
            self.mb_name_title_text = "Име"
            self.mb_model_title_text = "Модел"
            self.mb_serial_number_title_text = "Сериен номер"
            self.mb_version_title_text = "Версия"
            self.physical_ram_frame_title = "СТАТИСТИКА ЗА ИЗПОЛЗВАНЕТО \
НА ОПЕРАТИВНАТА ПАМЕТ"
            self.virtual_ram_frame_title = "СТАТИСТИКА ЗА ИЗПОЛЗВАНЕТО НА \
ВИРТУАЛНАТА ПАМЕТ (SWAP ФАЙЛ)"
            self.ram_total_title_text = "Общо, МБ"
            self.ram_used_title_text = "Използвано, МБ"
            self.ram_free_title_text = "Свободно, МБ"
            self.ram_percent_title_text = "Процент"
            self.disk_table_frame_title = "СТАТИСТИКА ЗА ИЗПОЛЗВАНЕ НА ДИСКОВЕ"
            self.gen_title = "Име"
            self.disk_total_title = "Общо, ГБ"
            self.disk_used_title = "Изп., ГБ"
            self.disk_free_title = "Своб., ГБ"
            self.disk_percent_title = "Процент"
            self.tom_id_title = "ID на том"
            self.time_types = ["12 ч", "24 ч"]
            self.display_modes = ["Скривай", "Не скривай"]
            self.moving_options = ["Да", "Не"]

        elif self.func2_mode.current() == 8:  # kazakh
            self.application_title = "CPU, RAM, Дискілердің мониторы"
            self.date_time_frame_title = "КҮНІ МЕН УАҚЫТЫ"
            self.exit_button_title = "Шығу"
            self.format_lab_title = "Уақыт Форматы"
            self.quick_functions_title = "ЖЫЛДАМ ФУНКЦИЯЛАР"
            self.func1_lab_title = "Көрсету Режимі"
            self.func2_lab_title = "Тіл"
            self.func3_lab_title = "Жылжыту"
            self.cpu_button_title = "CPU"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Дискілер"
            self.general_info_frame_title = "ЖАЛПЫ АҚПАРАТ"
            self.brand_title_text = "Атауы"
            self.arch_title_text = "Сәулет Түрі"
            self.proc_title_text = "Процессор"
            self.cache_l2_title_text = "L2 Деректер Кэші, КБ/ядро"
            self.cpu_min_freq_title_text = "Мин. Жиілік, МГц"
            self.cpu_max_freq_title_text = "Макс. Жиілік, МГц"
            self.cpu_cur_freq_title_text = "Ағымдағы Жиілік, МГц"
            self.cpu_load_frame_title = "CPU ЯДРОЛАРЫН ЖҮКТЕУ"
            self.core_title = "Core"
            self.bios_frame_title = "BIOS ТУРАЛЫ"
            self.bios_version_title_text = "BIOS Нұсқасы"
            self.bios_name_title_text = "Атауы"
            self.smbios_version_title_text = "SMBIOS Нұсқасы"
            self.bios_release_title_text = "Шығарылым Күні"
            self.ram_info_frame_title = "ЖАЛПЫ АҚПАРАТ"
            self.module_name_title_text = "Атауы"
            self.serial_number_title_text = "Реттік Нөмірі"
            self.module_size_title_text = "Сыйымдылығы, ГБ"
            self.ram_type_title_text = "Жад Түрі"
            self.ram_count_title_text = "Слоттар саны"
            self.motherboard_frame_title = "АНАЛЫҚ ПЛАТА ТУРАЛЫ"
            self.mb_name_title_text = "Атауы"
            self.mb_model_title_text = "Моделі"
            self.mb_serial_number_title_text = "Реттік Нөмірі"
            self.mb_version_title_text = "Нұсқа"
            self.physical_ram_frame_title = "ФИЗИКАЛЫҚ ЖЕДЕЛ ЖАД ПАЙДАЛАНУ СТАТИСТИКАСЫ"
            self.virtual_ram_frame_title = "ВИРТУАЛДЫ ЖЕДЕЛ ЖАД ПАЙДАЛАНУ \
СТАТИСТИКАСЫ (SWAP ФАЙЛЫ)"
            self.ram_total_title_text = "Барлығы, МБ"
            self.ram_used_title_text = "Пайдаланылған, МБ"
            self.ram_free_title_text = "Тегін, МБ"
            self.ram_percent_title_text = "Пайыз"
            self.disk_table_frame_title = "ДИСКІЛЕРДІ ПАЙДАЛАНУ СТАТИСТИКАСЫ"
            self.gen_title = "Атауы"
            self.disk_total_title = "Барл., ГБ"
            self.disk_used_title = "Пайд., ГБ"
            self.disk_free_title = "Тегін, ГБ"
            self.disk_percent_title = "Пайыз"
            self.tom_id_title = "Көлем ID-ы"
            self.time_types = ["12 сағат", "24 сағат"]
            self.display_modes = ["Жасыру", "Жасырмау"]
            self.moving_options = ["Иә", "Жоқ"]

        elif self.func2_mode.current() == 9:  # macedonian
            self.application_title = "Монитор на процесорот, RAM меморија, дискови"
            self.date_time_frame_title = "ДАТУМ И ВРЕМЕ"
            self.exit_button_title = "Излез"
            self.format_lab_title = "Временски Формат"
            self.quick_functions_title = "БРЗИ ФУНКЦИИ"
            self.func1_lab_title = "Режим На Прикажување"
            self.func2_lab_title = "Јазик"
            self.func3_lab_title = "Преместување"
            self.cpu_button_title = "Процесор"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Дискови"
            self.general_info_frame_title = "ОПШТИ ИНФОРМАЦИИ"
            self.brand_title_text = "Име"
            self.arch_title_text = "Тип на архитектура"
            self.proc_title_text = "Процесор"
            self.cache_l2_title_text = "Кеш на податоците L2, КБ/јадро"
            self.cpu_min_freq_title_text = "Мин. фреквенција, МХц"
            self.cpu_max_freq_title_text = "Макс. фреквенција, МХц"
            self.cpu_cur_freq_title_text = "Акт. фреквенција, МХц"
            self.cpu_load_frame_title = "ВЧИТУВАЊЕ НА ЈАДРАТА НА ПРОЦЕСОРОТ"
            self.core_title = "Јадро"
            self.bios_frame_title = "ЗА БИОС"
            self.bios_version_title_text = "BIOS верзија"
            self.bios_name_title_text = "Име"
            self.smbios_version_title_text = "SMBIOS верзија"
            self.bios_release_title_text = "Датум на издавање"
            self.ram_info_frame_title = "ОПШТИ ИНФОРМАЦИИ"
            self.module_name_title_text = "Име"
            self.serial_number_title_text = "Сериски број"
            self.module_size_title_text = "Капацитет, ГБ"
            self.ram_type_title_text = "Тип на меморија"
            self.ram_count_title_text = "Број на слотови"
            self.motherboard_frame_title = "ЗА МАТИЧНАТА ПЛОЧА"
            self.mb_name_title_text = "Име"
            self.mb_model_title_text = "Модел"
            self.mb_serial_number_title_text = "Сериски број"
            self.mb_version_title_text = "Верзија"
            self.physical_ram_frame_title = "СТАТИСТИКА ЗА УПОТРЕБА НА ФИЗИЧКА МЕМОРИЈА"
            self.virtual_ram_frame_title = "СТАТИСТИКА ЗА УПОТРЕБА НА ВИРТУЕЛНА МЕМОРИЈА \
(ДАТОТЕКА SWAP)"
            self.ram_total_title_text = "Вкупно, МБ"
            self.ram_used_title_text = "Користени, МБ"
            self.ram_free_title_text = "Слободен, МБ"
            self.ram_percent_title_text = "Процент"
            self.disk_table_frame_title = "СТАТИСТИКА ЗА КОРИСТЕЊЕ НА ДИСКОВИ"
            self.gen_title = "Име"
            self.disk_total_title = "Вкупно,ГБ"
            self.disk_used_title = "Корис.,ГБ"
            self.disk_free_title = "Слоб., ГБ"
            self.disk_percent_title = "Процент"
            self.tom_id_title = "ID за том"
            self.time_types = ["12 ч", "24 ч"]
            self.display_modes = ["Скриј", "Не криј"]
            self.moving_options = ["Да", "Не"]

        elif self.func2_mode.current() == 10:  # russian
            self.application_title = "Монитор процессора, оперативной памяти, дисков"
            self.date_time_frame_title = "ДАТА И ВРЕМЯ"
            self.exit_button_title = "Язык"
            self.format_lab_title = "Формат времени"
            self.quick_functions_title = "БЫСТРЫЕ ФУНКЦИИ"
            self.func1_lab_title = "Режим отображения"
            self.func2_lab_title = "Язык"
            self.func3_lab_title = "Перемещение"
            self.cpu_button_title = "Процессор"
            self.ram_button_title = "Оперативная память"
            self.disk_button_title = "Диски"
            self.general_info_frame_title = "ОБЩАЯ ИНФОРМАЦИЯ"
            self.brand_title_text = "Название"
            self.arch_title_text = "Тип архитектуры"
            self.proc_title_text = "Процессор"
            self.cache_l2_title_text = "Кэш данных L2, КБ/ядро"
            self.cpu_min_freq_title_text = "Мин. частота, МГц"
            self.cpu_max_freq_title_text = "Макс. частота, МГц"
            self.cpu_cur_freq_title_text = "Текущая частота, МГц"
            self.cpu_load_frame_title = "ЗАГРУЗКА ЯДЕР ЦП"
            self.core_title = "Ядро"
            self.bios_frame_title = "О BIOS"
            self.bios_version_title_text = "Версия BIOS"
            self.bios_name_title_text = "Имя"
            self.smbios_version_title_text = "Версия SMBIOS"
            self.bios_release_title_text = "Дата выпуска"
            self.ram_info_frame_title = "ОБЩАЯ ИНФОРМАЦИЯ"
            self.module_name_title_text = "Имя"
            self.serial_number_title_text = "Серийный номер"
            self.module_size_title_text = "Вместимость, ГБ"
            self.ram_type_title_text = "Тип памяти"
            self.ram_count_title_text = "Количество слотов"
            self.motherboard_frame_title = "О МАТЕРИНСКОЙ ПЛАТЕ"
            self.mb_name_title_text = "Имя"
            self.mb_model_title_text = "Модель"
            self.mb_serial_number_title_text = "Серийный номер"
            self.mb_version_title_text = "Версия"
            self.physical_ram_frame_title = "СТАТИСТИКА ИСПОЛЬЗОВАНИЯ ФИЗИЧЕСКОЙ ОПЕРАТИВНОЙ \
ПАМЯТИ"
            self.virtual_ram_frame_title = "СТАТИСТИКА ИСПОЛЬЗОВАНИЯ ВИРТ. ОПЕР. ПАМЯТИ \
(ФАЙЛ ПОДКАЧКИ)"
            self.ram_total_title_text = "Всего, МБ"
            self.ram_used_title_text = "Использовано, МБ"
            self.ram_free_title_text = "Свободно, МБ"
            self.ram_percent_title_text = "Процент"
            self.disk_table_frame_title = "СТАТИСТИКА ИСПОЛЬЗОВАНИЯ ДИСКОВ"
            self.gen_title = "Имя"
            self.disk_total_title = "Всего, ГБ"
            self.disk_used_title = "Исп., ГБ"
            self.disk_free_title = "Своб., ГБ"
            self.disk_percent_title = "Процент"
            self.tom_id_title = "ID тома"
            self.time_types = ["12 ч", "24 ч"]
            self.display_modes = ["Скрывать", "Не скрывать"]
            self.moving_options = ["Да", "Нет"]

        elif self.func2_mode.current() == 11:  # serbian
            self.application_title = "Монитор процесора, RAM-а, дискова"
            self.date_time_frame_title = "ДАТУМ И ВРЕМЕ"
            self.exit_button_title = "Излаз"
            self.format_lab_title = "Формат времена"
            self.quick_functions_title = "БРЗЕ ФУНКЦИЈЕ"
            self.func1_lab_title = "Режим приказа"
            self.func2_lab_title = "Језик"
            self.func3_lab_title = "Покретни"
            self.cpu_button_title = "Процесор"
            self.ram_button_title = "RAM"
            self.disk_button_title = "Дискови"
            self.general_info_frame_title = "ОПШТЕ ИНФОРМАЦИЈЕ"
            self.brand_title_text = "Име"
            self.arch_title_text = "Тип архитектуре"
            self.proc_title_text = "Процесор"
            self.cache_l2_title_text = "L2 кеш меморија, КБ/језгро"
            self.cpu_min_freq_title_text = "Мин. фреквенција, МХц"
            self.cpu_max_freq_title_text = "Макс. фреквенција, МХц"
            self.cpu_cur_freq_title_text = "Тренутна фреквенција, МХц"
            self.cpu_load_frame_title = "ОПТЕРЕЋЕЊЕ ЈЕЗГРА ПРОЦЕСОРА"
            self.core_title = "Језгро"
            self.bios_frame_title = "О BIOS"
            self.bios_version_title_text = "Верзија BIOS-а"
            self.bios_name_title_text = "Имя"
            self.smbios_version_title_text = "Верзија SMBIOS-а"
            self.bios_release_title_text = "Датум изласка"
            self.ram_info_frame_title = "ОПШТЕ ИНФОРМАЦИЈЕ"
            self.module_name_title_text = "Име"
            self.serial_number_title_text = "Серијски број"
            self.module_size_title_text = "Обим, ГБ"
            self.ram_type_title_text = "Врста меморије"
            self.ram_count_title_text = "Број слотова"
            self.motherboard_frame_title = "Информације о матичној плочи".upper()
            self.mb_name_title_text = "Име"
            self.mb_model_title_text = "Модел"
            self.mb_serial_number_title_text = "Серијски број"
            self.mb_version_title_text = "Верзија"
            self.physical_ram_frame_title = "СТАТИСТИКА УПОТРЕБЕ ФИЗИЧКЕ RAM МЕМОРИЈЕ"
            self.virtual_ram_frame_title = "ВИРТУЕЛНЕ RAM МЕМОРИЈЕ (SWAP ДАТОТЕКА)"
            self.ram_total_title_text = "Укупно, МБ"
            self.ram_used_title_text = "Коришћен, МБ"
            self.ram_free_title_text = "Слободно, МБ"
            self.ram_percent_title_text = "Проценат"
            self.disk_table_frame_title = "СТАТИСТИКА УПОТРЕБЕ ДИСКА"
            self.gen_title = "Име"
            self.disk_total_title = "Укупно, ГБ"
            self.disk_used_title = "Коришћ., ГБ"
            self.disk_free_title = "Слоб., ГБ"
            self.disk_percent_title = "Проценат"
            self.tom_id_title = "Том ID"
            self.time_types = ["12 сати", "24 сати"]
            self.display_modes = ["Сакрити", "Не сакрити"]
            self.moving_options = ["Да", "Не"]

        self.title(self.application_title)
        self.exit_button["text"] = self.exit_button_title
        self.format_lab["text"] = self.format_lab_title
        self.func1_lab["text"] = self.func1_lab_title
        self.func2_lab["text"] = self.func2_lab_title
        self.func3_lab["text"] = self.func3_lab_title
        self.cpu_button["text"] = self.cpu_button_title
        self.ram_button["text"] = self.ram_button_title
        self.disk_button["text"] = self.disk_button_title
        self.date_time_frame["text"] = self.date_time_frame_title
        self.quick_functions["text"] = self.quick_functions_title
        self.general_info_frame["text"] = self.general_info_frame_title
        self.brand_title["text"] = self.brand_title_text
        self.arch_title["text"] = self.arch_title_text
        self.proc_title["text"] = self.proc_title_text
        self.cache_l2_title["text"] = self.cache_l2_title_text
        self.cpu_min_freq_title["text"] = self.cpu_min_freq_title_text
        self.cpu_max_freq_title["text"] = self.cpu_max_freq_title_text
        self.cpu_cur_freq_title["text"] = self.cpu_cur_freq_title_text
        self.cpu_load_frame["text"] = self.cpu_load_frame_title
        self.bios_frame["text"] = self.bios_frame_title
        self.bios_version_title["text"] = self.bios_version_title_text
        self.bios_name_title["text"] = self.bios_name_title_text
        self.smbios_version_title["text"] = self.smbios_version_title_text
        self.bios_release_title["text"] = self.bios_release_title_text
        self.motherboard_frame["text"] = self.motherboard_frame_title
        self.mb_name_title["text"] = self.mb_name_title_text
        self.mb_model_title["text"] = self.mb_model_title_text
        self.mb_serial_number_title["text"] = self.mb_serial_number_title_text
        self.mb_version_title["text"] = self.mb_version_title_text
        self.physical_ram_frame["text"] = self.physical_ram_frame_title
        self.virtual_ram_frame["text"] = self.virtual_ram_frame_title
        self.ram_total_title["text"] = self.ram_total_title_text
        self.ram_used_title["text"] = self.ram_used_title_text
        self.ram_free_title["text"] = self.ram_free_title_text
        self.ram_percent_title["text"] = self.ram_percent_title_text
        self.ram2_total_title["text"] = self.ram_total_title_text
        self.ram2_used_title["text"] = self.ram_used_title_text
        self.ram2_free_title["text"] = self.ram_free_title_text
        self.ram2_percent_title["text"] = self.ram_percent_title_text
        self.disk_table_frame["text"] = self.disk_table_frame_title
        self.headings[0]["text"] = self.gen_title
        self.headings[1]["text"] = self.disk_total_title
        self.headings[2]["text"] = self.disk_used_title
        self.headings[3]["text"] = self.disk_free_title
        self.headings[4]["text"] = self.disk_percent_title
        self.headings[5]["text"] = self.tom_id_title
        self.time_formats["values"] = self.time_types
        self.func1_mode["values"] = self.display_modes
        self.func3_mode["values"] = self.moving_options
        self.ram_info_frame["text"] = self.ram_info_frame_title
        self.module_name_title["text"] = self.module_name_title_text
        self.serial_number_title["text"] = self.serial_number_title_text
        self.ram_type_title["text"] = self.ram_type_title_text
        self.ram_count_title["text"] = self.ram_count_title_text
        self.module_size_title["text"] = self.module_size_title_text
            
        self.reset_positions()
        

    def exit(self):
        self.destroy()
        sys.exit()
        

if __name__ == "__main__":
    root = App()
    root.mainloop()
