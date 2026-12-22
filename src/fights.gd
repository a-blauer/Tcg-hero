class_name Fights
## 1.7.0: which script runs which boss.
static func of(id: String) -> BossFight:
	match id:
		"meadow_1": return FightsGreen.Nettlegrin.new()
		"meadow_2": return FightsGreen.Bristleback.new()
		"meadow_3": return FightsGreen.SlimeKing.new()
		"forest_1": return FightsGreen.Briarback.new()
		"forest_2": return FightsGreen.Broodmother.new()
		"forest_3": return FightsGreen.HollowStag.new()
		"autumn_1": return FightsGreen.MillerGrist.new()
		"autumn_2": return FightsGreen.BlackWing.new()
		"autumn_3": return FightsGreen.HarvestWarden.new()
	return BossFight.new()
