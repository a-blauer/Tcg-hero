class_name TipButton
extends Button
## A button whose longer notes are laid out (TipText). UIKit.button and Desk.hot make these.
func _make_custom_tooltip(t: String) -> Object: return TipText.of(t) if TipText.wants(t) else null
