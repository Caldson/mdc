import tkinter as tk
from tkinter import messagebox, filedialog, ttk
import mido
root = tk.Tk()
root.resizable(False, False)
root.title("MDC 黑乐谱制作器")
midi = selected_style = progress_window = progress_bar = progress_label = None
rootf = tk.Frame(root)
rootf.pack(side=tk.TOP, anchor="w")
def choose_midi_file():
    global midi
    try:
        path = filedialog.askopenfilename(title="选择MIDI文件", filetypes=[("标准MIDI文件", "*.mid")])
        if not path:
            return
        import os
        file_size = os.path.getsize(path) * 1024
        if file_size > 100:
            if file_size >= (1024 ** 5):
                messagebox.showerror("错误", f"我们不允许打开大于或等于PB级别的文件，因为它太慢了。")
                return
            else:
                if not messagebox.askyesno("警告", f"MIDI大于100KB（当前大小：{file_size / 1024:.2f}KB），会导致打开速度缓慢，是否继续？"):
                    return
        midi = mido.MidiFile(path)
        del path
        total_ticks = 0
        for track in midi.tracks:
            track_ticks = sum(msg.time for msg in track)
            if track_ticks > total_ticks:
                total_ticks = track_ticks
        ticks_per_second = midi.ticks_per_beat * 2
        midi_duration = total_ticks / ticks_per_second
        if midi_duration < 60:
            if not messagebox.askyesno("错误", f"你的MIDI文件时长不足1分钟（当前时长：{midi_duration:.2f}秒）。\n是否继续？"):
                midi = None
                return
    except Exception as e:
        messagebox.showerror("错误", f"加载MIDI文件时出错：{str(e)}")
        midi = None
def import_plugin():
    try:
        import json
        plugin_path = filedialog.askopenfilename(title="选择插件配置文件", filetypes=[("JSON配置文件", "*.json")])
        if not plugin_path:
            return
        config = {}
        with open(plugin_path, 'r', encoding='utf-8') as f:
            config = json.load(f)
        success_message = []
        if 'bars_max_size' in config:
            try:
                max_tracks = int(config['bars_max_size'])
                tracks_entry.config(from_=1, to=max_tracks)
                success_message.append(f"音轨数量范围已设置为1-{max_tracks}")
            except ValueError:
                messagebox.showerror("错误", "插件配置文件中的bars_max_size值无效")
                return
        if 'progress_bar_color' in config:
            try:
                color_value = config['progress_bar_color']
                if color_value != 'default':
                    success_message.append(f"进度条颜色已设置为{color_value}")
                else:
                    success_message.append("进度条颜色已恢复为默认")
            except Exception as e:
                pass
        if 'bars_color' in config:
            try:
                color_value = config['bars_color']
                if color_value != 'default':
                    tracks_entry.config(troughcolor=color_value)
                    success_message.append(f"音轨滑块颜色已设置为{color_value}")
                else:
                    success_message.append("音轨滑块颜色已恢复为默认")
            except Exception as e:
                pass
        if success_message:
            messagebox.showinfo("成功", f"插件导入成功！\n" + "\n".join(success_message))
        else:
            messagebox.showerror("错误", "插件配置文件中缺少必要的配置项")
    except json.JSONDecodeError as e:
        messagebox.showerror("错误", f"JSON文件解析错误：{str(e)}")
    except Exception as e:
        messagebox.showerror("错误", f"导入插件时出错：{str(e)}")
def create_plugin_model():
    model, path = "{\n    \"bars_max_size\": 20,\n    \"progress_bar_color\": \"default\",\n    \"bars_color\": \"default\",\n}", filedialog.asksaveasfilename(title="选择插件模板保存位置", defaultextension=".json", filetypes=[("JSON配置文件", "*.json")])
    if path:
        with open(path, 'w', encoding='utf-8') as f:
            f.write(model)
tracks_entry_frame = tk.Frame(rootf)
tracks_entry_frame.pack(side=tk.TOP, anchor="w")
tracks_entry_label = tk.Label(tracks_entry_frame, text="选择黑乐谱音轨数量：").pack(side=tk.LEFT)
tracks_entry = tk.Scale(tracks_entry_frame, from_=1, to=20, orient=tk.HORIZONTAL, width=15, length=500)
tracks_entry.pack(side=tk.LEFT)
choose_midi_file_frame = tk.Frame(rootf)
choose_midi_file_frame.pack(side=tk.TOP, anchor="w")
choose_midi_file_button, import_plugin_button, create_plugin_button = tk.Button(choose_midi_file_frame, text="选择MIDI文件", command=choose_midi_file), tk.Button(choose_midi_file_frame, text="导入插件", command=import_plugin), tk.Button(choose_midi_file_frame, text="创建插件模板", command=create_plugin_model)
choose_midi_file_button.pack(side=tk.LEFT)
import_plugin_button.pack(side=tk.LEFT)
create_plugin_button.pack(side=tk.LEFT)
choose_style_frame = tk.Frame(rootf)
choose_style_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=5)
choose_style_label = tk.Label(choose_style_frame, text="选择黑乐谱样式").pack(anchor="w")
style_mode_frame = tk.Frame(choose_style_frame)
style_mode_frame.pack(anchor="w")
def update_style_buttons():
    create_style_buttons()
style_mode_label = tk.Label(style_mode_frame, text="样式模式：").pack(side=tk.LEFT)
style_mode_var = tk.StringVar(value="使用单个样式")
style_mode_radiobutton1 = tk.Radiobutton(style_mode_frame, text="使用单个样式", variable=style_mode_var, value="使用单个样式", command=update_style_buttons).pack(side=tk.LEFT)
style_mode_radiobutton2 = tk.Radiobutton(style_mode_frame, text="使用多个样式", variable=style_mode_var, value="使用多个样式", command=update_style_buttons).pack(side=tk.LEFT)
select_buttons_frame = tk.Frame(style_mode_frame)
select_buttons_frame.pack(side=tk.LEFT, padx=10)
def select_all_styles():
    for style, var in style_vars.items():
        var.set(True)
def select_none_styles():
    for style, var in style_vars.items():
        var.set(False)
select_all_button = tk.Button(select_buttons_frame, text="全选", command=select_all_styles)
select_none_button = tk.Button(select_buttons_frame, text="全不选", command=select_none_styles)
select_all_button.pack(side=tk.LEFT)
select_none_button.pack(side=tk.LEFT)
select_buttons_frame.pack_forget()
styles = ["炫丽", "传统", "极简", "低配", "高配", "音符画1", "音符画2"]
for n in range(1, 251):
    styles.append(f"内置{n}")
style_var = tk.StringVar(value=styles[1])
style_vars = {style: tk.BooleanVar(value=False) for style in styles}
style_vars[styles[1]].set(True)
style_radiobuttons_frame = tk.Frame(choose_style_frame)
style_radiobuttons_frame.pack(anchor="w")
style_buttons = []
def create_style_buttons():
    global style_buttons
    for widget in style_radiobuttons_frame.winfo_children():
        widget.destroy()
    style_buttons.clear()
    mode = style_mode_var.get()
    if mode == "使用单个样式":
        select_buttons_frame.pack_forget()
        for n in range(1, 8):
            btn = tk.Radiobutton(style_radiobuttons_frame, text=styles[n-1], variable=style_var, value=styles[n-1])
            btn.grid(row=0, column=n-1, sticky='w')
            style_buttons.append(btn)
        for i in range(7, 257):
            row = 1 + (i - 7) // 15
            col = (i - 7) % 15
            btn = tk.Radiobutton(style_radiobuttons_frame, text=styles[i], variable=style_var, value=styles[i])
            btn.grid(row=row, column=col, sticky='w')
            style_buttons.append(btn)
    else:
        select_buttons_frame.pack(side=tk.LEFT, padx=10)
        for n in range(1, 8):
            btn = tk.Checkbutton(style_radiobuttons_frame, text=styles[n-1], variable=style_vars[styles[n-1]])
            btn.grid(row=0, column=n-1, sticky='w')
            style_buttons.append(btn)
        for i in range(7, 257):
            row = 1 + (i - 7) // 15
            col = (i - 7) % 15
            btn = tk.Checkbutton(style_radiobuttons_frame, text=styles[i], variable=style_vars[styles[i]])
            btn.grid(row=row, column=col, sticky='w')
            style_buttons.append(btn)
create_style_buttons()
progress_frame = tk.Frame(rootf)
progress_frame.pack(side=tk.TOP, anchor="w", padx=10, pady=10)
progress_label = tk.Label(progress_frame, text="准备中...")
progress_label.pack(anchor="w")
progress_bar = ttk.Progressbar(progress_frame, orient="horizontal", length=600, mode="determinate")
progress_bar.pack(anchor="w")
confirm_button = tk.Button(rootf, text="确认")
confirm_button.pack(side=tk.TOP, anchor="w", padx=10, pady=10)
传统 = []
for i in range(512):
    chord = []
    base = (i * 3) % 128
    for j in range(59):
        note = (base + j) % 128
        chord.append(note)
    传统.append(chord)
炫丽 = []
for i in range(512):
    chord = []
    for j in range(60):
        note = (i * 30 + j * 5) % 128
        chord.append(note)
    炫丽.append(chord)
极简 = []
for i in range(512):
    chord = []
    for j in range(59):
        note = (i * 11 + j * 7) % 128
        chord.append(note)
    极简.append(chord)
低配 = []
for i in range(128):
    chord = []
    for j in range(30):
        note = (i * 2 + j * 2) % 128
        chord.append(note)
    低配.append(chord)
高配 = []
for i in range(512):
    chord = []
    for j in range(100):
        note = (i * 32 + j * 21) % 128
        chord.append(note)
    高配.append(chord)
音符画1 = []
for i in range(512):
    chord = []
    for j in range(60):
        note = (i * 17 + j * 23) % 128
        chord.append(note)
    音符画1.append(chord)
音符画2 = []
for i in range(512):
    chord = []
    for j in range(60):
        note = (i + j * 26) % 128
        chord.append(note)
    音符画2.append(chord)
for n in range(1, 251):
    exec(f"内置{n} = []")
    if n >= 1 and n <= 10:
        a, b = 3 + 2 * (n - 1), 11 + 2 * (n - 1)
    elif n >= 11 and n <= 13:
        a, b = 23 + 2 * (n - 11), 31 + 2 * (n - 11)
    elif n >= 14 and n <= 50:
        a, b = 29 + 2 * (n - 14), 37 + 2 * (n - 14)
    elif n >= 51 and n <= 100:
        a, b = 89 + 2 * (n - 51), 103 + 2 * (n - 51)
    elif n >= 101 and n <= 150:
        a, b = 189 + 2 * (n - 101), 203 + 2 * (n - 101)
    elif n >= 151 and n <= 200:
        a, b = 289 + 2 * (n - 151), 303 + 2 * (n - 151)
    else:
        a, b = 389 + 2 * (n - 201), 403 + 2 * (n - 201)
    exec(f"for i in range(512):\n    chord = []\n    for j in range(60):\n        note = (i * {a} + j * {b}) % 128\n        chord.append(note)\n    内置{n}.append(chord)")
def confirm():
    global tracks_entry, rootf, style_var, selected_style, midi, style_mode_var, style_vars
    if not midi:
        messagebox.showerror("错误", "请选择MIDI文件")
        return
    mode = style_mode_var.get()
    if mode == "使用单个样式":
        selected_style = style_var.get()
    else:
        selected_styles = [style for style, var in style_vars.items() if var.get()]
        if not selected_styles:
            messagebox.showerror("错误", "请至少选择一个样式")
            return
        if len(selected_styles) > 5:
            if not messagebox.askyesno("警告", f"您选择了{len(selected_styles)}个样式，样式数量过多可能会导致性能问题。\n是否继续？"):
                return
        selected_style = selected_styles
    def disable_widget(widget):
        if isinstance(widget, (tk.Label, ttk.Progressbar)):
            return
        try:
            widget.config(state=tk.DISABLED)
        except:
            for child in widget.winfo_children():
                disable_widget(child)
    for widget in rootf.winfo_children():
        disable_widget(widget)
    process_midi("直到结束")
confirm_button.config(command=confirm)
def update_progress(value, text):
    global progress_bar, progress_label
    progress_bar['value'] = value
    progress_label.config(text=text)
    root.update()
def process_midi(selected_mode):
    global midi, selected_style, tracks_entry, progress_bar, progress_label
    style_map = {
        "传统": 传统, "炫丽": 炫丽, "极简": 极简, "低配": 低配, "高配": 高配, "音符画1": 音符画1, "音符画2": 音符画2,
    }
    for n in range(1, 251):
        exec(f"style_map['内置{n}'] = 内置{n}")
    if isinstance(selected_style, str):
        selected_list = style_map.get(selected_style)
        if not selected_list or len(selected_list) == 0:
            messagebox.showerror("错误", f"所选样式 '{selected_style}' 为空，无法创建音符")
            root.destroy()
            return
    else:
        selected_list = []
        for style in selected_style:
            style_data = style_map.get(style)
            if style_data:
                selected_list.extend(style_data)
        if not selected_list or len(selected_list) == 0:
            messagebox.showerror("错误", "所选样式为空，无法创建音符")
            root.destroy()
            return
    track_count = tracks_entry.get()
    total_chords = len(selected_list)
    total_repeats = 10
    total_notes_work = track_count * total_repeats * total_chords
    current_work = 0
    update_progress(10, "创建音轨中...")
    
    total_ticks = max(sum(msg.time for msg in track) for track in midi.tracks)
    
    for track_num in range(track_count):
        new_track = mido.MidiTrack()
        midi.tracks.append(new_track)
        new_track.append(mido.MetaMessage('track_name', name=f'Black MIDI Track {track_num + 1}', time=0))
        new_track.append(mido.Message('program_change', program=0, channel=0, time=0))
        track_progress = 10 + (track_num + 1) / track_count * 40
        update_progress(track_progress, f"创建音轨中... ({track_num + 1}/{track_count})")
        note_length = total_ticks // (total_chords * total_repeats * 3)
        if note_length < 1:
            note_length = 1
        current_track_ticks = 0
        for repeat_idx in range(total_repeats):
            for chord_idx, chord in enumerate(selected_list):
                if selected_mode == "直到结束":
                    if current_track_ticks >= total_ticks:
                        break
                for note in chord:
                    new_track.append(mido.Message('note_on', note=note, velocity=1, channel=0, time=0))
                for i, note in enumerate(chord):
                    if i == 0:
                        new_track.append(mido.Message('note_off', note=note, velocity=1, channel=0, time=note_length))
                    else:
                        new_track.append(mido.Message('note_off', note=note, velocity=1, channel=0, time=0))
                current_track_ticks += note_length
                if chord_idx < total_chords - 1:
                    new_track.append(mido.Message('note_on', note=0, velocity=1, channel=0, time=note_length))
                    new_track.append(mido.Message('note_off', note=0, velocity=1, channel=0, time=note_length))
                    current_track_ticks += note_length
                current_work += 1
                if chord_idx % 10 == 0 or chord_idx == total_chords - 1:
                    notes_progress = 50 + (current_work / total_notes_work) * 40
                    update_progress(notes_progress, f"创建音符中... (音轨 {track_num + 1}/{track_count})")
            if selected_mode == "直到结束" and current_track_ticks >= total_ticks:
                break
    output_path = filedialog.asksaveasfilename(title="保存MIDI文件", filetypes=[("标准MIDI文件", "*.mid")], defaultextension=".mid")
    if output_path:
        update_progress(95, "保存中...")
        try:
            midi.save(output_path)
            update_progress(100, "完成！")
            messagebox.showinfo("成功", f"已保存到：{output_path}")
            root.destroy()
        except PermissionError:
            messagebox.showerror("错误", f"无法保存文件：{output_path}\n请检查文件是否被其他程序打开，或者您是否有写入权限。")
            for widget in rootf.winfo_children():
                try:
                    widget.config(state=tk.NORMAL)
                except:
                    pass
        except Exception as e:
            messagebox.showerror("错误", f"保存文件时出错：{str(e)}")
            for widget in rootf.winfo_children():
                try:
                    widget.config(state=tk.NORMAL)
                except:
                    pass
    else:
        root.destroy()
root.mainloop()