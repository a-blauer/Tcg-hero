class_name Coin
## Gold, as it is counted and written. The purse holds tenths of a gold piece underneath (what was "100 gold" before 0.48.1 is "10 gold" now), but
## nothing is ever charged, paid or shown in tenths (0.49.1): every amount is rounded to whole gold first, and anything that costs or pays at all
## costs or pays at least one. So the purse is always a whole number, and what a ticket says is exactly what changes hands.
##   q(n)     the amount as it changes hands: n rounded to whole gold (in tenths, so a multiple of ten), at least one gold if n is above nothing
##   s(n)     the same, in words: "12"
##   roll(n)  for small finds (a few coins off an enemy): whole gold, with the odd tenths as the chance of one more, so the average is unchanged

static func q(n) -> int:
	var v := int(round(float(n)))
	if v == 0: return 0
	if v < 0: return -q(-v)
	return maxi(10, int(round(v / 10.0)) * 10)
static func s(n, plus := false) -> String:
	var v := q(n)
	return ("-" if v < 0 else ("+" if plus else "")) + str(absi(v) / 10)
static func roll(n) -> int:
	var v := maxi(0, int(round(float(n))))
	return (v / 10) * 10 + (10 if randf() * 10.0 < float(v % 10) else 0)
static func down(n) -> int: return (maxi(0, int(n)) / 10) * 10      # whole gold, rounded down (a share of what you have)
