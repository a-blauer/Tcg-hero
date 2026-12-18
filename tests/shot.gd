extends SceneTree
func _init():
	var n = ColorRect.new(); n.color = Color(0.2,0.5,0.3); n.size = Vector2(200,100); root.add_child(n)
	await process_frame; await process_frame; await process_frame
	var img = root.get_viewport().get_texture().get_image()
	img.save_png("/tmp/shot.png"); print("saved ", img.get_size()); quit()
