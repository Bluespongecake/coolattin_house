"""Joinery data. Every value: measured (tour ruler) / scaled (from the named photo) / estimated. SURVEY/rooms_*.json override it field by field.
HEX colours are paint colours judged from the daylight captures (estimated)."""
HALL={'MH-ST02','MH-ST03','EW-ST001'}                 # belong to module stairhall: leaves and linings only, no hall-side dressings
W0='#e9e6dc';WARM='#d9d3c4'
SK2=dict(h=.29,colour=W0);SK3=dict(h=.24,colour=W0)   # L2 .29 scaled from dining_room_entrance_detail.jpeg (doorway 1.0 m); L3 estimated
NEUTRAL=dict(wall='#cfcbc0',floor='#8d7b66',ceiling='#e4e1d8',wood='#dedad0',skirting=dict(h=.15),evidence='none',plain=True)
DEFAULT_MH=dict(wall='#cfcbc0',floor='#8d7b66',ceiling='#e8e5dc',wood=W0,skirting=SK3,cornice=dict(style='plain'))
DEFAULT_WING=dict(wall='#d3cdbd',floor='#8a765f',ceiling='#e4e1d8',wood=WARM,skirting=dict(h=.2),cornice=dict(style='small'))
ROOMS={
 # ---- principal floor
 'MH-L2010':dict(evidence='seen',floor_tex='j_bd_library',wall='#a08a55',per_wall={k:dict(tex=f'j_lib_{k}.jpg',size_m=[0,3.31],from_floor=.85) for k in 'NSEW'},
   unsure=['Library wallpaper hidden by furniture or cases: lower left of the east wall and its foot, south wall beside and above the windows, west wall round the door; filled with repeated paper from the left part of the west wall'],dado=dict(h=.92,colour='#8fa5b4',rail=W0,dentil=True),skirting=SK2,wood=W0,floor='#b98a58',board_dir='EW',ceiling='#dcd6c8',ceil_tex='j_ceilpaper',rose=.62,
   cornice=dict(style='library'),seats='SE',win_cornice=True,doorcase='console',src='L2_library_*.jpg, Library_night.jpeg'),
 'MH-L2011':dict(evidence='seen',wall='#b5381f',skirting=SK2,wood='#eceae4',floor='#5b3d28',board_dir='EW',ceiling='#e2dcd4',cornice=dict(style='cove'),seats='SW1',win_cornice=True,doorcase={'E':'console','N':'frieze'},src='L2_drawing_*.jpg, web_int_ballroom_red.jpg'),
 'MH-L2009':dict(evidence='seen',floor_tex='j_bd_dining',wall='#e0c88c',dado=dict(h=.92,colour='#d9bd9f',rail='#e8ebea'),skirting=SK2,wood=W0,floor='#7a473a',board_dir='EW',ceiling='#ddd8c8',cornice=dict(style='grand'),rose=.6,seats='SN',doorcase='frieze',src='L2_dining_*.jpg, dining_room_entrance_detail.jpeg, web_int_east_bow_dining.jpg'),
 'MH-L2-u01':dict(evidence='seen',wall='#e6c385',dado=dict(h=.92,colour='#9a2c3a',rail='#dfe6e6'),skirting=SK2,wood='#e6e8e4',floor='#69503f',board_dir='EW',ceiling='#ddd3bd',cornice=dict(style='band',style_key='band'),doorcase='plain',src='L2_study_*.jpg'),
 'MH-L2017':dict(evidence='seen',floor_tex='j_bd_billiards',wall='#b6cabc',dado=dict(h=.92,colour='#8f99b6',rail='#e9e0c6'),skirting=dict(h=.29,colour='#e9e3d0'),wood='#ebe6d8',floor='#a8652c',board_dir='EW',ceiling='#d9d2cc',cornice=dict(style='cove',style_key='cove'),win_cornice='#2a1915',doorcase='plain',src='L2_billiards_*.jpg'),
 'MH-L2007':dict(evidence='partial',wall='#e3e4e4',wall_tex='j_dresspaper.jpg',wall_tex_m=[2.1,4.6],skirting=SK2,wood=W0,floor='#6d635a',board_dir='EW',ceiling='#cfcac2',cornice=dict(style='grand'),src='L2_dressing_N.jpg, L2_dressing_from_dining.jpg',unsure=['south and east walls of the Dressing Room (only the north end and one side are in a picture); the long bar counter is left out as a later fitting']),
 'MH-L2-u02':dict(evidence='seen',wall='#d2b184',skirting=SK2,wood='#dcd6c6',floor='#6f5550',board_dir='NS',floor_finish='carpet',ceiling='#d3bfa0',cornice=dict(style='grand'),ribs=[17.86,20.63],doorcase=dict(S='frieze'),src='L2_corridor_looking_*.jpg, web_int_corridor_compartmented.jpg'),
 # ---- family floor
 'MH-ST03':dict(evidence='seen',wall='#e2c169',floor='#8b8276',board_dir='EW',ceiling='#c9c4ba',wood=W0,skirting=SK3,src='family_levle.jpeg'),
 'MH-ST02':dict(evidence='seen',wall='#d8b254',floor='#b9b6ad',floor_finish='hex',ceiling='#e8e5dc',wood='#ddd8ca',skirting=SK2,src='dining_room_entrance_detail.jpeg'),
 'MH-L3015':dict(evidence='seen',wall='#a8c0b6',dado=dict(h=.80,colour='#d3d1dc',rail='#d3d1dc'),skirting=dict(h=.24,colour='#d3d1dc'),wood='#c2cdc8',floor='#8f8380',board_dir='EW',ceiling='#aab3a6',cornice=dict(style='small'),src='L3015_*.jpg'),
 'MH-L3014':dict(evidence='seen',wall='#c0cbc3',dado=dict(h=.76,colour='#c9d3d0',rail='#c9d3d0'),skirting=dict(h=.21,colour='#c9d3d0'),wood='#c4cfc9',floor='#5d3f3a',board_dir='EW',ceiling='#cdd2c8',cornice=dict(style='plain'),src='L3014_*.jpg'),
 'MH-L3010':dict(evidence='seen',wall='#86c2b6',dado=dict(h=.76,colour='#93cdc8',rail='#93cdc8'),skirting=dict(h=.21,colour='#93cdc8'),wood=W0,floor='#a28070',board_dir='NS',ceiling='#93bcae',cornice=dict(style='small'),win_wood='#c6d0d3',src='L3010_*.jpg'),     # door and its frame white: the owner's choice; the tour shows them turquoise
 'MH-L3017':dict(evidence='partial',wall='#c98d3c',dado=dict(h=.80,colour='#dcdedb',rail='#e6e6e2'),src='L3017_N.jpg, dado height by eye'),
 'MH-L3009':dict(evidence='seen',wall='#dccfba',dado=dict(h=.76,colour='#d8ccb8',rail='#dedacf'),skirting=dict(h=.21,colour='#dedacf'),wood='#e4e1d8',floor='#a0958b',board_dir='NS',ceiling='#d8d0c2',cornice=dict(style='small'),src='L3009_*.jpg'),
 'MH-L3007':dict(evidence='seen',wall='#e4d5ba',dado=dict(h=.76,colour='#e3dfd6',rail='#e3dfd6'),skirting=dict(h=.21,colour='#e3dfd6'),wood='#e4e1d8',floor='#8a5f4c',floor_finish='carpet',ceiling='#ddd5c5',cornice=dict(style='small'),src='L3007_*.jpg'),
 'MH-L3-u02':dict(evidence='seen',wall='#8a7450',dado=dict(h=.85,colour='#8a7450',rail='#d9d2b8'),skirting=SK3,wood='#dcd6bd',floor='#7d7368',board_dir='NS',ceiling='#dedacf',cornice=dict(style='grand3'),src='web_int_family_corridor.jpg'),
 # ---- service floor and East Wing: published photographs, rooms placed by the tour's floor names (plan_tour_floor1/2.jpg)
 **{k_:dict(evidence='seen',wall='#d3cfc2',dado=dict(h=1.35,colour='#3f8c7c',norail=True),skirting=dict(h=.1,colour='#357566'),floor='#8b8983',floor_finish='flags',ceiling='#d8d6ca',cornice=None,src='tour, floor 1: kitchen passage and yard corridor') for k_ in('WW-L1-u01','WW-L1-u02','MY-L1-u10','MY-L1-u11')},
 'WW-L1-u03':dict(evidence='seen',wall='#d6cdb4',floor='#7d736a',floor_finish='flags',ceiling='#d8d6ca',cornice=None,skirting=dict(h=.1),src='tour, floor 2: passage from the half landing'),
 'WW-L1023':dict(evidence='seen',wall='#cfccb8',dado=dict(h=1.45,colour='#57524b',norail=True),skirting=dict(h=.12,colour='#4b4641'),wood='#766b5f',floor='#8b8983',floor_finish='flags',ceiling='#d8d6ca',cornice=None,src='web_int_kitchen_range_2026.jpg, web_int_kitchen_windows_and_tunnel_2026.jpg',unsure=['exact place of the kitchen range along the west wall, read off the tour floor plan (+/-.5 m); long dresser under the windows left out']),
 'EW-L1002':dict(evidence='partial',wall='#7f8c90',skirting=dict(h=.29,colour='#dcdad2'),wood='#dcdad2',floor='#7a6a58',board_dir='NS',ceiling='#dcd9cf',cornice=dict(style='plain'),src='web_int_eastwing_bay_frenchdoor_and_walledgarden_gate_2026.jpg',unsure=['Morning Room: only the bay is in a picture; its other walls and chimneypiece are not placed']),
 'MH-L1010':dict(evidence='seen',wall='#bdb5a3',wall_tex='j_limerubble.jpg',wall_tex_m=[2.4,2.4],skirting=False,cornice=None,floor='#5c5148',floor_finish='flags',ceiling='#c9c2b2',vault='barrel',src='L1010_beer_cellar_E.jpg, L1010_steps_down_to_subcellar_S.jpg',unsure=['the open stair down to the lower cellar in the NW corner and the iron hoist are not built']),
 'EW-L1001':dict(evidence='partial',wall='#cfcfca',skirting=dict(h=.38,colour='#dcdbd4'),wood='#e0dfd8',floor='#a8a59c',floor_finish='flags',ceiling='#d6d5cf',cornice=None,picture_rail=dict(h=3.07,impost=True),vault=True,src='EWL1001_E.jpg, EWL1001_W.jpg, web_int_eastwing_vaulted_hall_steps.jpg, '+'web_int_basement_room_fireplace_northhall_2026.jpg',unsure=['Main Hall of the East Wing: height of the chimneypiece (about 1.65, scaled from one oblique view) and its carving, built plain']),
 'EW-L2-u02':dict(evidence='seen',wall='#d6c9a6',skirting=dict(h=.25,colour='#dcd6c6'),wood='#e2ddd0',floor='#8f8a80',board_dir='NS',ceiling='#d8d1bf',cornice=dict(style='plain'),src='web_int_eastwing_corridor_and_library_cornice_2026.jpg'),
 'EW-L2005':dict(evidence='partial',wall='#cbc6ba',skirting=dict(h=.29,colour=W0),wood='#dcd8cc',floor='#7b6d5d',board_dir='EW',ceiling='#dad6ca',cornice=dict(style='plain'),src='web_int_eastwing_bay_rooms_2026.jpg'),
 'EW-L2001':dict(evidence='partial',wall='#cbc6ba',skirting=dict(h=.29,colour=W0),wood='#dcd8cc',floor='#7b6d5d',board_dir='NS',ceiling='#dad6ca',cornice=dict(style='plain'),src='web_int_eastwing_bay_rooms_2026.jpg',unsure=["Lady Fitzwilliam's Room: its chimneypiece (place and width measured, design not in any picture) and the worn dark paper of the bay-room photograph"]),
 'MH-L1017':dict(evidence='partial',wall='#a6b6bd',skirting=dict(h=.18,colour='#93abaa'),wood='#93abaa',floor='#8b867c',floor_finish='flags',ceiling='#c9b0a4',cornice=None,src='web_int_basement_arched_cupboard_corridor_2026.jpg, web_int_basement_arches_dumbwaiter_door_2026.jpg',unsure=["Housekeeper's Room: the pale blue room with arched cupboards in the pictures is probably this one, but the cupboards are not placed on a wall and so not built"]),
}
# ---- chimneypieces. style: library | adam | plain | bedroom ; w,h = overall width of the surround and height of the shelf
FIRES={
 'MH-L2010':dict(style_key='library',w=1.68,h=1.40,material='brown veined marble'),   # scaled from Library_night.jpeg (0.00292 m/px at the wall)
 'MH-L2011':dict(style_key='adam',w=1.76,h=1.50,material='white painted'),            # tour ruler: 2.0 over the shelf, 1.5 high
 'EW-L1001':dict(style_key='plain',w=2.20,h=1.65,colour='#dedcd4',detail='brackets consoles',material='painted stone, gadrooned frieze on carved brackets'),   # width: tour floor plan; height scaled from EWL1001_E.jpg
 'EW-L2005':dict(style_key='plain',w=1.66,h=1.35,colour='#8f9193',detail='flutes roundels',material='grey marble, fluted'),   # web_int_eastwing_bay_rooms_2026.jpg, right; width: tour floor plan
 'EW-L2001':dict(style_key='plain',w=1.60,h=1.35,colour='#dcdad2',material='not in any picture'),   # width: tour floor plan
 'WW-L3030':dict(style_key='adam',w=1.59,h=1.36,colour='#ddd6c0',material='painted, swagged frieze, red tiled slips'),   # width: survey; height scaled from WWL3_room_E_wall.jpg
 'MH-L3004':dict(style_key='plain',w=1.43,h=1.40,colour='#dfe1df',material='not in any picture'),   # place and width: tour floor plan
 'MH-L3017':dict(style_key='plain',w=1.12,h=1.30,colour='#e6e4dd',detail='flutes tablet',material='white, carved'),   # L3017_N.jpg, height by eye
 # opt keys: colour, slip (flat stone or tile border), frame (iron inner frame), cheek (splayed tiled sides), hearth, back, detail words: flutes roundels brackets consoles shaped
 'MH-L2009':dict(style_key='plain',w=1.90,h=1.42,colour='#262c33',slip='#2b2320',frame='#2a2220',hearth='#4b525a',detail='flutes roundels shaped',material='black slate, cast-iron arched insert'),   # scaled L2_dining_N_wall.jpg by the .92 dado
 'MH-L2007':dict(style_key='plain',w=1.60,h=1.35,colour='#262c33',slip='#2b2320',frame='#2a2220',hearth='#4b525a',detail='roundels',material='black slate'),   # seen from afar in L2_dressing_N.jpg, details estimated
 'MH-L2-u01':dict(style_key='plain',w=1.86,h=1.32,colour='#dfe3e2',back='#a08a6e',detail='consoles tablet',material='white marble, brick infill'),   # L2_study_S_chimneypiece.jpg
 'MH-L3014':dict(style_key='plain',w=1.30,h=1.33,colour='#5c5c6b',cheek='#5d1013',hearth='#a69488',detail='roundels shaped thinshelf',material='cast iron, red tiled cheeks'),   # L3014_E.jpg by the .76 dado
 'MH-L3015':dict(style_key='plain',w=1.40,h=1.45,colour='#dcdade',slip='#c5b7a2',frame='#26262c',cheek='#e2dcc6',hearth='#55565a',detail='brackets',material='white painted wood, marble slip, iron and tile insert'),   # L3015_N_fireplace.jpg
 'MH-L3009':dict(style_key='plain',w=1.30,h=1.43,colour='#e4e2dc',frame='#3a2c24',cheek='#e2dccb',hearth='#5d5f63',detail='brackets',material='white painted wood, iron and tile insert'),   # L3009_W.jpg
 'MH-L3010':dict(style_key='plain',w=1.30,h=1.25,colour='#d9cfc6',frame='#2b2526',hearth='#5b4f4b',detail='flutes',material='white paint over black, flaking'),   # L3010_N.jpg, oblique: +/-.1
 'MH-L3007':dict(style_key='plain',w=1.55,h=1.40,colour='#dfe1df',slip='#a9705c',frame='#1f1f22',cheek='#e4e2da',hearth='#4c4c4e',detail='flutes tablet',material='white painted, pink marble slip, tiled insert'),   # L3007_N.jpg, from afar
 # hearths the plan parser misses: recess positions read from model.json room outlines (plan), snags_interior.md item 18
 '_extra':[dict(floor=2,c=(19.97,34.45),w=1.42,dep=.56,code='EW-L2001',cut=True,src='plan recess, tour floor plan'),dict(floor=1,c=(20.15,32.19),w=1.80,dep=.28,code='EW-L1001',cut=True,src='plan recess, EWL1001_E.jpg'),dict(floor=2,c=(20.43,25.9),w=1.0,dep=.12,code='EW-L2005',cut=False,src='tour floor plan'),
           dict(floor=2,c=(1.445,8.42),w=1.05,dep=.55,code='MH-L2-u01',cut=True,src='plan recess, L2_study_S_chimneypiece.jpg'),
           dict(floor=3,c=(-4.40,27.1),w=1.0,dep=.12,code='WW-L3030',cut=False,src='WWL3_room_E_wall.jpg'),dict(floor=3,c=(22.313,8.25),w=.90,dep=.12,code='MH-L3004',cut=False,src='tour floor plan'),dict(floor=3,c=(2.535,22.4),w=.80,dep=.12,code='MH-L3017',cut=False,src='L3017_N.jpg, tour floor plan'),
           dict(floor=3,c=(5.93,4.84),w=1.34,dep=.51,code='MH-L3014',cut=True,src='plan recess, L3'),
           dict(floor=3,c=(6.15,3.34),w=1.20,dep=.54,code='MH-L3010',cut=True,src='plan recess, L3'),
           dict(floor=3,c=(8.53,19.48),w=1.53,dep=.74,code='MH-L3018',cut=True,src='plan recess, L3')],
}
# ---- fixed fittings that stop the skirting: plan boxes [x0,y0,x1,y1], h above floor
LIB=dict(y=7.29,top=2.76,counter=1.05,door=(15.03,16.01),bays=((14.02,15.02),(16.03,17.22),(19.69,20.75),(20.75,21.81),(21.81,22.87)),niche=((17.22,17.69),(19.20,19.69)),mantel=(17.69,19.20),apex=3.49,eave=3.27)
#    ^ all scaled from Library_night.jpeg, tied to the plan at the doorway jamb (x 16.01) and the hearth centre (x 18.46); it lands on the east corner (x 22.87) to 2 cm
FITTINGS={'MH-L2010':[dict(box=[13.9,6.88,15.02,7.4],h=2.7),dict(box=[16.03,6.88,23.0,7.4],h=2.7)],
 'MH-L2017':[dict(box=[6.44,22.19,7.6,22.8],h=.9)]}      # low cupboard, L2_billiards_N_wall.jpg
# rooms whose walls are one flat colour, without paint texture or baked shading: the curved rooms and the turquoise room (the owner's choice)
FLAT={'MH-L1017','MH-L1008','MH-L2-u01','MH-L2009','MH-L3015','MH-L3004','MH-L3010'}
