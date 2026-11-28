class_name PressureOverlay
extends Control
## Overlay for a PressureTask: question, countdown bar, remaining seconds and number entry.
## Built in code. Call bind(task) with a started task; the overlay shows itself, ticks the task
## from _process while visible and RUNNING, and hides on solved/failed.
## Input: digits 0-9 / keypad append (max 2), Backspace deletes, Enter submits.

const TEXT_HEADER := "SECURITY LOCK"
const TEXT_HINT := "Type the answer, Enter to confirm"

const MAX_DIGITS := 2
const URGENT_TIME := 3.0  # bar turns red in the last seconds
const COL_BAR := MenuScreen.COL_FOCUS
const COL_BAR_URGENT := Color("D8453A")
const COL_BAR_BG := MenuScreen.COL_BACKDROP
const QUESTION_SIZE := 96
const ENTRY_SIZE := 64
const HINT_SIZE := 26

var task: PressureTask
var entry: String = ""

var _bar: ProgressBar
var _bar_fill: StyleBoxFlat
var _seconds_label: Label
var _question_label: Label
var _entry_label: Label

func _init() -> void:
	visible = false
	mouse_filter = Control.MOUSE_FILTER_IGNORE
	set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	_build()

func bind(new_task: PressureTask) -> void:
	_unbind()
	task = new_task
	entry = ""
	if task == null:
		visible = false
		return
	task.solved.connect(_on_finished)
	task.failed.connect(_on_finished)
	visible = task.state == PressureTask.State.RUNNING
	_refresh()

## Fraction of the countdown still left, 0..1.
func bar_fraction() -> float:
	if task == null: return 0.0
	return clampf(task.time_left / PressureTask.COUNTDOWN, 0.0, 1.0)

func _process(delta: float) -> void:
	if task == null or not visible or task.state != PressureTask.State.RUNNING: return
	task.tick(delta)
	_refresh()

func _unhandled_input(event: InputEvent) -> void:
	if task == null or not visible or task.state != PressureTask.State.RUNNING: return
	var key := event as InputEventKey
	if key == null or not key.pressed or key.echo: return
	var digit := _digit_of(key.keycode)
	if digit >= 0:
		if entry.length() < MAX_DIGITS: entry += str(digit)
	elif key.keycode == KEY_BACKSPACE:
		entry = entry.left(entry.length() - 1)
	elif key.keycode == KEY_ENTER or key.keycode == KEY_KP_ENTER:
		if entry != "": task.submit(entry.to_int())
	else:
		return
	get_viewport().set_input_as_handled() if is_inside_tree() else null
	_refresh()

func _digit_of(keycode: int) -> int:
	if keycode >= KEY_0 and keycode <= KEY_9: return keycode - KEY_0
	if keycode >= KEY_KP_0 and keycode <= KEY_KP_9: return keycode - KEY_KP_0
	return -1

func _on_finished() -> void:
	visible = false
	_refresh()

func _unbind() -> void:
	if task == null: return
	if task.solved.is_connected(_on_finished): task.solved.disconnect(_on_finished)
	if task.failed.is_connected(_on_finished): task.failed.disconnect(_on_finished)

func _refresh() -> void:
	_question_label.text = task.question if task != null else ""
	_entry_label.text = entry if entry != "" else "_"
	var fraction := bar_fraction()
	_bar.value = fraction
	var left := task.time_left if task != null else 0.0
	_seconds_label.text = str(ceili(left))
	_bar_fill.bg_color = COL_BAR_URGENT if left <= URGENT_TIME else COL_BAR

func _build() -> void:
	var back := ColorRect.new()
	back.color = Color(MenuScreen.COL_BACKDROP, 0.88)
	back.mouse_filter = Control.MOUSE_FILTER_IGNORE
	back.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(back)
	var center := CenterContainer.new()
	center.mouse_filter = Control.MOUSE_FILTER_IGNORE
	center.set_anchors_and_offsets_preset(Control.PRESET_FULL_RECT)
	add_child(center)
	var panel := PanelContainer.new()
	var box := StyleBoxFlat.new()
	box.bg_color = MenuScreen.COL_PANEL
	box.border_color = MenuScreen.COL_COPPER
	box.set_border_width_all(2)
	box.set_corner_radius_all(MenuScreen.PANEL_RADIUS)
	box.set_content_margin_all(MenuScreen.PANEL_PADDING)
	panel.add_theme_stylebox_override("panel", box)
	panel.custom_minimum_size.x = MenuScreen.PANEL_WIDTH
	center.add_child(panel)
	var column := VBoxContainer.new()
	column.add_theme_constant_override("separation", 24)
	panel.add_child(column)
	column.add_child(_label(TEXT_HEADER, MenuScreen.TITLE_SIZE, MenuScreen.COL_WARNING))
	var rule := ColorRect.new()
	rule.color = MenuScreen.COL_COPPER
	rule.custom_minimum_size = Vector2(0, 2)
	column.add_child(rule)
	_question_label = _label("", QUESTION_SIZE, MenuScreen.COL_TEXT)
	column.add_child(_question_label)
	var row := HBoxContainer.new()
	row.add_theme_constant_override("separation", 24)
	column.add_child(row)
	_bar = ProgressBar.new()
	_bar.min_value = 0.0
	_bar.max_value = 1.0
	_bar.step = 0.0
	_bar.show_percentage = false
	_bar.size_flags_horizontal = Control.SIZE_EXPAND_FILL
	_bar.custom_minimum_size = Vector2(0, 32)
	var bg := StyleBoxFlat.new()
	bg.bg_color = COL_BAR_BG
	_bar_fill = StyleBoxFlat.new()
	_bar_fill.bg_color = COL_BAR
	_bar.add_theme_stylebox_override("background", bg)
	_bar.add_theme_stylebox_override("fill", _bar_fill)
	row.add_child(_bar)
	_seconds_label = _label("", MenuScreen.ITEM_SIZE, MenuScreen.COL_TEXT)
	row.add_child(_seconds_label)
	_entry_label = _label("_", ENTRY_SIZE, MenuScreen.COL_FOCUS)
	column.add_child(_entry_label)
	column.add_child(_label(TEXT_HINT, HINT_SIZE, MenuScreen.COL_COPPER))

func _label(text: String, size: int, color: Color) -> Label:
	var label := Label.new()
	label.text = text
	label.add_theme_font_size_override("font_size", size)
	label.add_theme_color_override("font_color", color)
	return label
