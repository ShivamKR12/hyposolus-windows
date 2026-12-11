save_data = dict(
unlocked_spells = Array2D.from_string('''00100000
00100000
00010110
00000000
00000000
00000000
00000000
00000000
''', split_lines_on='', convert_to_type=int),
equipped_spells = [None, None, None, None, None, None, None],
current_level_coordinates = Vec2(0,0),
blink_distance = 6,
blink_cooldown = .2,
blink_recharge_rate = 2,
max_blinks = 3,
unlocked_currencies = ['sand', 'sun', 'shadow', 'storm', 'storm_shard'],
)
