extends SceneTree
## comic_art_plates test: checks every delivered intro art plate against the
## production rules of docs/design/comic/style-guide-variant-2.md: plate size, the
## closed eight-colour palette (within a small per-channel tolerance), and that the
## plate is not blank. Plates that do not exist yet are skipped, not failed. It never
## judges likeness, composition or baked text - those stay a visual review.

const STYLE_GUIDE := "docs/design/comic/style-guide-variant-2.md"
# Plate size, section "Panel format": "One panel per file: 1920x1080, 16:9 ...".
const PLATE_SIZE := Vector2i(1920, 1080)
# Palette, section "Palette": "All colours are from ... section 2; no other hue is
# allowed. Only the shadow and highlight opacities vary." The eight base colours:
const PALETTE := [
	Color("11151E"),  # Ground shadow
	Color("23525B"),  # Petrol
	Color("B77850"),  # Oxidised copper
	Color("51436E"),  # Far violet
	Color("CAD5CF"),  # Broken light edge
	Color("62D6CC"),  # Interaction / checkpoint
	Color("F2B05E"),  # Telegraph
	Color("992D3C"),  # Danger / blood
]
# Blend tones are allowed by section "Line and shading": "Two-tone cel: base plus
# `#11151E` at 35% multiply for shadow and `#CAD5CF` at 20% screen for one highlight;
# hard shadow edges." So each base colour is allowed together with its 35% multiply
# shadow and its 20% screen highlight, and nothing else.
const SHADOW := Color("11151E")
const HIGHLIGHT := Color("CAD5CF")
const SHADOW_OPACITY := 0.35
const HIGHLIGHT_OPACITY := 0.20
const PER_CHANNEL_TOLERANCE := 12  # 0..255, generous for 8-bit rounding only
const MIN_IN_PALETTE_RATIO := 0.90  # section "Do and don't": "Use the eight palette values"
const MIN_PALETTE_COLOURS := 4  # a plate is not blank with at least four distinct base colours

const DIR := "res://assets/comic"
const GLOB := "intro_panel_*_art.png"

var failures := 0
var _allowed: Array[Color] = []  # base + shadow + highlight, one entry per tone
var _allowed_base: Array[int] = []  # base palette index of each tone in _allowed

func _initialize():
	call_deferred("run")

func check(label: String, ok: bool, detail := "") -> void:
	print("COMIC_ART %s %s %s" % ["PASS" if ok else "FAIL", label, detail])
	if not ok:
		failures += 1

func run():
	if not OS.get_user_data_dir().begins_with("/tmp/"):
		print("COMIC_ART FAIL user data dir must be under /tmp/, got %s (run via tools/run_tests.sh)" % OS.get_user_data_dir())
		quit(2)
		return

	_build_allowed()
	var plates := _existing_plates()
	if plates.is_empty():
		# Not every plate is delivered yet: nothing to check, and that is not a failure.
		check("plates present", true, "0 plates found, skipped")
		print("COMIC_ART SUMMARY failures=", failures)
		quit(0)
		return

	for path in plates:
		_check_plate(path)

	print("COMIC_ART SUMMARY failures=", failures)
	quit(1 if failures else 0)

func _build_allowed() -> void:
	_allowed.clear()
	_allowed_base.clear()
	for i in PALETTE.size():
		var base: Color = PALETTE[i]
		_allowed.append(base)
		_allowed_base.append(i)
		_allowed.append(_shadow_of(base))
		_allowed_base.append(i)
		_allowed.append(_highlight_of(base))
		_allowed_base.append(i)

func _shadow_of(base: Color) -> Color:
	# lerp(base, base * SHADOW, SHADOW_OPACITY) per channel.
	var out := Color()
	out.r = base.r + (base.r * SHADOW.r - base.r) * SHADOW_OPACITY
	out.g = base.g + (base.g * SHADOW.g - base.g) * SHADOW_OPACITY
	out.b = base.b + (base.b * SHADOW.b - base.b) * SHADOW_OPACITY
	return out

func _highlight_of(base: Color) -> Color:
	# screen = 1 - (1 - base) * (1 - HIGHLIGHT); lerp(base, screen, HIGHLIGHT_OPACITY).
	var out := Color()
	out.r = base.r + (1.0 - (1.0 - base.r) * (1.0 - HIGHLIGHT.r) - base.r) * HIGHLIGHT_OPACITY
	out.g = base.g + (1.0 - (1.0 - base.g) * (1.0 - HIGHLIGHT.g) - base.g) * HIGHLIGHT_OPACITY
	out.b = base.b + (1.0 - (1.0 - base.b) * (1.0 - HIGHLIGHT.b) - base.b) * HIGHLIGHT_OPACITY
	return out

func _existing_plates() -> Array[String]:
	var result: Array[String] = []
	var da := DirAccess.open(DIR)
	if da == null:
		return result
	var names := da.get_files()
	names.sort()
	for f in names:
		if f.match(GLOB):
			result.append(DIR + "/" + f)
	return result

func _check_plate(path: String) -> void:
	var name := path.get_file()
	var file := FileAccess.open(path, FileAccess.READ)
	if file == null:
		check("%s loads" % name, false, "FileAccess error %d" % FileAccess.get_open_error())
		return
	var img := Image.new()
	var err := img.load_png_from_buffer(file.get_buffer(file.get_length()))
	if err != OK or img.is_empty():
		check("%s loads as an Image" % name, false, "load_png_from_buffer error %d" % err)
		return
	check("%s loads as an Image" % name, true)

	var size := img.get_size()
	check("%s plate size 1920x1080" % name, size == PLATE_SIZE, "%dx%d" % [size.x, size.y])

	img.convert(Image.FORMAT_RGBA8)  # guarantees an alpha channel to read
	var opaque := 0
	var in_palette := 0
	var present := {}
	for y in size.y:
		for x in size.x:
			var c := img.get_pixel(x, y)
			if c.a < 0.999:
				continue  # transparent, not an opaque pixel
			opaque += 1
			var match_index := _match(c)
			if match_index >= 0:
				in_palette += 1
				present[_allowed_base[match_index]] = true

	if opaque == 0:
		check("%s palette >= 90%%" % name, false, "no opaque pixels")
		check("%s not blank" % name, false, "0 distinct palette colours")
		return

	var ratio := float(in_palette) / float(opaque)
	check("%s palette >= 90%%" % name, ratio >= MIN_IN_PALETTE_RATIO, "%.1f%% of %d opaque pixels on palette" % [ratio * 100.0, opaque])
	# Distinct *base* palette colours, not blend tones: two colours plus their shadow
	# and highlight are still only two palette colours and count as blank.
	check("%s not blank" % name, present.size() >= MIN_PALETTE_COLOURS, "%d distinct palette colours" % present.size())

func _match(c: Color) -> int:
	# Nearest allowed tone (base, shadow or highlight) within PER_CHANNEL_TOLERANCE on
	# every channel; -1 when off-palette. Nearest keeps a pixel attributed to the right
	# base colour even when a shadow and a highlight are both close.
	var best := -1
	var best_dist := 256
	for i in _allowed.size():
		var a := _allowed[i]
		var d := 0
		d = maxi(d, absi(roundi(c.r * 255.0) - roundi(a.r * 255.0)))
		d = maxi(d, absi(roundi(c.g * 255.0) - roundi(a.g * 255.0)))
		d = maxi(d, absi(roundi(c.b * 255.0) - roundi(a.b * 255.0)))
		if d < best_dist:
			best_dist = d
			best = i
	if best_dist <= PER_CHANNEL_TOLERANCE:
		return best
	return -1
