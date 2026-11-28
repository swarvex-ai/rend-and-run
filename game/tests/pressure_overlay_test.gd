extends SceneTree
# PressureOverlay: typed digits, max 2, Backspace, Enter solves/fails, bar follows time_left, unbound is inert.
var failures := 0
func _initialize(): call_deferred("run")
func check(label: String, ok: bool, detail := "") -> void:
	print("PRESSURE_OVERLAY %s %s %s" % ["PASS" if ok else "FAIL", label, detail])
	if not ok: failures += 1
func key(code: int) -> InputEventKey:
	var e := InputEventKey.new()
	e.keycode = code
	e.pressed = true
	return e
func make_task(seed_value: int) -> PressureTask:
	var t := PressureTask.new()
	t.start(seed_value)
	return t
func run():
	if not OS.get_user_data_dir().begins_with("/tmp/"): quit(2); return
	var ov := PressureOverlay.new()
	root.add_child(ov)
	# Not bound: ignores input and ticking.
	ov._unhandled_input(key(KEY_5))
	ov._process(1.0)
	check("unbound overlay does nothing", ov.entry == "" and not ov.visible)
	var t := make_task(1)
	ov.bind(t)
	check("bind shows overlay", ov.visible)
	check("question shown", ov._question_label.text == t.question)
	ov._unhandled_input(key(KEY_3))
	ov._unhandled_input(key(KEY_KP_4))
	check("digits typed and shown", ov.entry == "34" and ov._entry_label.text == "34")
	ov._unhandled_input(key(KEY_7))
	check("max 2 digits", ov.entry == "34")
	ov._unhandled_input(key(KEY_BACKSPACE))
	check("backspace deletes", ov.entry == "3" and ov._entry_label.text == "3")
	ov._unhandled_input(key(KEY_BACKSPACE))
	ov._unhandled_input(key(KEY_BACKSPACE))
	check("backspace on empty is safe", ov.entry == "")
	# Bar follows time_left.
	ov._process(3.0)
	check("tick lowers time_left", is_equal_approx(t.time_left, PressureTask.COUNTDOWN - 3.0))
	check("bar fraction follows time_left", is_equal_approx(ov._bar.value, t.time_left / PressureTask.COUNTDOWN))
	check("seconds shown", ov._seconds_label.text == str(ceili(t.time_left)))
	check("bar not urgent early", ov._bar_fill.bg_color == PressureOverlay.COL_BAR)
	ov._process(t.time_left - 2.0)
	check("bar turns red in last 3 s", ov._bar_fill.bg_color == PressureOverlay.COL_BAR_URGENT)
	# Right answer.
	for ch in str(t.answer):
		ov._unhandled_input(key(KEY_0 + int(ch)))
	ov._unhandled_input(key(KEY_ENTER))
	check("right answer solves", t.state == PressureTask.State.SOLVED)
	check("overlay hides on solved", not ov.visible)
	# Wrong answer.
	var t2 := make_task(2)
	ov.bind(t2)
	var wrong := (t2.answer + 1) % 100
	for ch in str(wrong):
		ov._unhandled_input(key(KEY_0 + int(ch)))
	ov._unhandled_input(key(KEY_ENTER))
	check("wrong answer fails", t2.state == PressureTask.State.FAILED)
	check("overlay hides on failed", not ov.visible)
	# Timeout hides too, and a hidden overlay does not tick.
	var t3 := make_task(3)
	ov.bind(t3)
	ov._process(PressureTask.COUNTDOWN + 1.0)
	check("timeout fails and hides", t3.state == PressureTask.State.FAILED and not ov.visible)
	var t4 := make_task(4)
	ov.bind(t4)
	ov.visible = false
	ov._process(1.0)
	check("hidden overlay does not tick", t4.time_left == PressureTask.COUNTDOWN)
	print("PRESSURE_OVERLAY failures=%d" % failures)
	quit(1 if failures > 0 else 0)
