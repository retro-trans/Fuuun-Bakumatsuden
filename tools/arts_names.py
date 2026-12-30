"""English names by native action ID. Each source row keeps its own key."""
# The last two groups are scripted variants marked with a colon or a star.
# Keep both prefixes in ASCII so duplicate names are distinguishable.
ACTIONS="""Dummy|Test Down|Test Up|Test Left|Test Right|Test Thrust|Spear T Up|Spear T Down|Spear T L|Spear T R
Spear T Jab|Blade Finish|Spear Finish|Gun Finish|Dash Cut|Dash Draw|Dash Spear|Dash Shot|Rise Down|Rise Up
Rise Left|Rise Right|Rise Thrust|Prone Down|Prone Up|Prone Left|Prone Right|Prone Jab|Draw Rise D|Draw Rise U
Draw Rise L|Draw Rise R|Draw Rise T|Draw Prone D|Draw Prone U|Draw Prone L|Draw Prone R|Draw Prone T|Spear Rise D|Spear Rise U
Spear Rise L|Spear Rise R|Spear Rise T|Spr Prone D|Spr Prone U|Spr Prone L|Spr Prone R|Spr Prone T|Rise Shot|Prone Shot
Foot Blade|Old Rifle|New Rifle|High Ram|Low Ram|Center Ram|Hasso Ram|Draw Ram|Spear Ram|Bayonet Ram
Tri Cut|Centipede|May Rain|Phantom Leaf|White Water|Swallow|Tiger's Maw|Still Bloom|White Bolt|Cross Cut
Fall Split|Twin Falls|Immovable|Woodpecker|Lone Moon|Glide Kill|Hoof Break|Pine Needle|Glide Blade|Tree Hollow
High Test 2|Maple Dance|Tengu Slayer|Helm Split|Peak Drop|First Thrust|Mirror Moon|Fury|Wind Scythe|Flying Jab
Yamato Jab|Carnage|Moon Scoop|Dust Scoop|Okita Rush|Hazy Flash|Gale|Majesty|Earth Stomp|Mid Test 1
Mid Test 2|Mid Test 3|Mid Test 4|Rime|Genbu|Sanzu Blade|Blaze Blade|Windmill|Blade Dance|Flying Hem
Six Paths|Last Rites|Frost Sweep|Hibiscus|Dust|Dust Bolt|Return Cut|Resolve|Small Wheel|Low Test 2
Low Test 3|Low Test 4|Pine Blight|Ground Rush|Winter Wind|Twist Blow|Swallow Turn|Flowing Wave|Wave Blade|Grace
Wild Goose|Valor Blade|Twin Wings|Sand Sweep|Cloud Drake|Kick Flurry|Hidden Dirk|Mighty Cut|Hasso Test 1|Hasso Test 2
Hasso Test 3|Hasso Test 4|Draw Shot|Night Crow|Flying Knee|Six Shots|Ten Shots|Ghost Fire|Leap Draw|Blade Draw
Palm Slap|Sumo Slap|Iron Fan|Fan Dance|Whirlwind|Quick Draw|White Flash|Swift Wave|Line Draw|Wide Sweep
Uppercut|Water Moon|Backwash|Waterwheel|Chaos|Air Frenzy|Zanshin|Agyu|Thunder|Demon Host
Iron Might|Hagakure|Rifle Shot|Cross Block|Slip Flash|High Line|Satsuma Toss|Flow Blade|Wrist Turn|Raider
Slide Drop|Slide Drop|Hand Turn|Hand Turn|Side Block|Side Block|Jab Return|Flash Break|Bane Flash|Dancing Leaf
Rising Turn|Clinch Push|Dirk Pull|Beat Thrust|Rise Block|Rise Flurry|Steel Blade|Steel Blade|Sidestep|Sidestep
Side Arc|Side Arc|Pin Down|Wind In|Swift Pin|Bait Strike|Coil Sweep|Coil Lift|Parry Push|Pull Aside
Gut Slash|Genbu Arc|Blade Block|Blade Block|Twist Blade|Twist Blade|White Bowl|White Bowl|Deflect|Sweep Aside
Oneness|Daybreak|Beat Lift|Blade Slip|Turn Strike|Beat Down|Mole|Step Lift|Bat Aside|Bat Aside
Side Return|Side Return|Demon Bind|Demon Bind|Slap|Heavy Blow|Fan Return|Circle Throw|Blade Catch|Hilt Stop
Hip Wheel|Twist Pin|Dirk Block|Neck Throw|Neck Throw|Knee Strike|Knee Strike|Double Knee|Double Knee|Body Lean
Draw Sweep|Parry Test 1|Parry Test 2|Parry Test 3|Parry Test 4|Spear Slip|Spear Drop|Spear Dodge|Spear Dodge|Spear Pull
Dodge Kick|Top Spin|Spear Turn|Spear Turn|Kick Return|Head Block|Spear Swing|Spear Block|Spear Block|Shaft Kick
Slip Smash|Spear Slam|Sweep Block|Sweep Block|Slip Ram|Blade Turn|Shaft Drop|Spear Slap|Spear Slap|Spear Grab
Block Jab|Block Sweep|Block Shot|Coil Jab|Coil Slash|Coil Shot|Stop Lift|Stop Lift|Stop Thrust|Stop Thrust
Stop Shot|Stop Shot|Stock Bash|Slap Cut|Slap Shot|Circle Throw|Wind In|Blade Bash|Beat Kick|Beat Down
Kick Slash|Sweep Blow|Right Sweep|Right Rush|Elbow|Elbow Lift|Elbow Drop|Swing Round|Hilt Bash|Hilt Fury
Pin Down|Slap|Slap Flurry|Divine Might|Blade Push|Pin Sweep|Pin Kick|Shldr Throw|Rain of Cuts|Taboo Thrust
Hip Slash|Hip Push|Elbow Break|Basara|Blade Bind|Wind Up|Coiling Arc|Pry and Lift|Fold Thrust|Fold Palm
Arm Throw|Bind Return|Twin Bind|Wrist Twist|Flash Lock|Power Lock|Close Slash|Ram and Stab|Rear Hilt|Low Bind
Wild Cut|Wild Flurry|Shoulder Cut|Swift Jab|Demon Jab|Hip Sweep|Plexus Jab|Orb Wheel|Draw Lift|Draw Bind
Wrist Turn|Draw Ram|Spring Haze|Headbutt|Head to Hilt|Open Test 1|Open Test 2|Open Test 3|Pin and Cut|Blade Pin
Pin and Slap|Stomp Shot|Heel Hook|Wave Return|Hook Turn|Hook Flurry|Dirk Drag|Cock's Neck|Rising Break|Lift Strike
Lift Smash|Fan Lift|Hilt Sweep|Bone Crush|Bone Burst|Beast Cup|Hilt Pin|Naruto|Gluttony|Break Test 1
Break Test 2|:Capture|:Capture|:Chaos|:Chaos 2|:Winter Wind|:Hilt Bash|:Play Dead|:Dragon Fist|:Hard Chase
:Swallow|:Water Moon|:Night Crow|:Hijikata SP|:Woodpecker|:Hidden Edge|:Genbu|:High Chase|:Centipede 1|:Tengu Kill
:Wrist Twist|:Dust Trio|:Hasso Chase|:Wave Blade|:Ghost Fire|:Flowing|:Flying Jab|:Yamato Alt|:Wave Alt|:Fang Frenzy
:Hip Throw|:Jab Rush|:Sanzu 2|:Evade|:Waterwheel|:Tri Cut|:Ox Cut|:Taboo Jab|:Orders|:Grace 5
:Elbow Break|:Down Cut|:Still 1|:Night 1|:Night 2|*Shldr Cut|*Wild Goose|*Coil Sweep|*Woodpeck 2|*Elbow
*Wind In|*Test Thrust|*Shldr Toss|*Shadow Arc|*Hasso Break|*May Rain|*Rain Cuts|*Carnage|*Zanshin|*Waterwheel
*Cross Cut|*Head Hilt|*Mirror Moon|*Six Paths|*Dirk Break|*Maple Dance|*Dirk Block|*Test Up|*Grace 2|*White Bolt
*Twin Wings|*Moon Wave|*Naruto|*Blaze Blade|*High Charge|*Mid Charge|*Draw Charge|*Genbu Push|*Helm Split|*Misty Rain
*Test Down|*White Water|*Wind Scythe|*Sanzu Blade|*Wave Return|*Twin Falls|*Gut Slash|*Wind Up|*Flowing|*Last Rites
*Leap Draw|*Dust Scoop|*Ground Rush|*Yamato Jab|*Centipede|*Kick Flurry|*Iron Fan|*Wide Sweep|*Swallow 2|*Water Moon
*Coiling Arc|*Woodpeck 1|*Massacre|*June Rain|*Hip Push|*Draw Hold 1|*High Hold 2|*Moon 2|*Hasso Hold2|*Wheel 2
*Naruto Sea|*Rain Fury"""
COMBOS="""Lance - Instant|Lance - Flash|Pincer - Hazy Moon|Pincer - Blood Mist|Nine Gates - Rime|Nine Gates - Foghorn|Nine Gates - Fog Bell
Grass - Tree Feller|Grass - Blade Lock|Dragons - Blade Lock|Mountain - Mad Moon|Surround - Two Rats|Surround - Three Rats|Surround - Four Rats
Twin Blades - Force|Twin Blades - Fury|Twin Blades - Grief|Surge - Firelight|Unbroken Thunder|The Abyss|Surge - Kingfisher
Surge - Waterfall|Omens - Yin and Yang|Omens - Flying Cloud|Omens - Scatter|Grass - Sand Ripples|Grass - Fleeting Grace|Grass - Sandstorm
Dragons - Skull Split|Branding Iron|Inverted Skewer|Mountain - Fire Cart|Mountain - Sentinel|Surround - Flood|Surround - Mist
Surround - Demon Host|Underworld - Void|Drunken Wanderer|Thudding Hooves|Gut Splitter|Afterglow|Feather on Water
Crystal Chime|Roaring Wild Cherry|Vanguard Dust|Hare Slayer|Fang Frenzy|Forbidden Hook Turn|Red Light in Darkness
Petal Thrust Flurry|Azure Flash|Sleeping Ox Cut|Capture I|Capture II|Capture I X|Capture II X"""

def names(block,count):
    width=10 if count==492 else 7
    left=count
    for i,line in enumerate(block.splitlines()):
        parts=line.split('|')
        if len(parts)!=min(left,width) or any(not name.strip() for name in parts):
            raise ValueError((i,parts))
        left-=len(parts)
        yield from parts
    if left:
        raise ValueError(f'Missing {left} of {count} move names')
