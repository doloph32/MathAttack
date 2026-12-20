"""The eight chapters. Grid tokens mark actors and landmarks on the walkable terrain.
s = start, n = guide, 123 = sentinels, abc = respective seals, | = gate, * = boss, x = chest.
"""
NAMES = ("Briarbell", "Frostfall Pass", "Willowmere", "Coral Reach",
         "Sunspire Sands", "Emberforge", "Moonclock", "Dawn Citadel")
COLORS = ("#ffcf79", "#8eeadc", "#a0ed94", "#7eebff", "#ffcf76", "#ff9877", "#d6afff", "#ffea9c")
TITLES = ("The Spring Coronation", "The Frozen Keep", "Roots of the Bell", "Song of the Tides",
          "The Lost Meridian", "Heart of the Mountain", "The Stolen Hour", "The Eighth Chime")
ENDINGS = (
    ("Knight of Spring", "The queen knights Pip as Briarbell's bells ring out.",
     "An owl brings news from the north. Three watchfires have gone dark."),
    ("The thaw begins", "As the river thaws, it carries a tiny acorn trapped in ice.",
     "Lumi knows its tree. It stands in the heart of Willowmere."),
    ("The first green shoot", "The elder stag bows. The silver roots hum with a distant song.",
     "Follow the song downstream to the islands of Coral Reach."),
    ("The tide turns", "The sea dragon dives, revealing a compass made of sunstone.",
     "Its needle points inland, towards the ruins of Sunspire Sands."),
    ("The sun returns", "At sunset the sphinx opens a hidden stair beneath the dunes.",
     "From the dark below comes the ring of a smith's hammer."),
    ("A bell of living steel", "The giant strikes a final blow. A new bell sings in the heat.",
     "It rings thirteen times. Someone has stolen an hour from Moonclock."),
    ("The midnight hour", "All the clocks strike together. The sky opens into a golden stair.",
     "One last voice is missing from the chorus of the eight realms."),
    ("Keeper of the Eight", "The seraph lowers its blade. Pip rings the bell at the edge of the sky.",
     "Eight voices answer. Even the smallest bell in Briarbell can be heard."),
)

LAYOUTS = {
    3: (
        "..1...###..a..#####",
        "....#...+.....#....",
        "###.###.#.#.###....",
        "..n...#...#..3#....",
        "s...#...x.##..|..*.",
        "..#...###+#...#....",
        ".#...2....#..c#.x..",
        "..+...##.....##....",
        "x##.b.##..#...#####",
    ),
    4: (
        "###..a###x..#######",
        "#..1..#+#..c..#....",
        "#.....+++.....#....",
        "##+#+####..3..#.x..",
        "s.n#...###+##+#....",
        "...###.###....#..*.",
        "#+#...2...++..|....",
        "...+....b.##..#....",
        "x..##....##########",
    ),
    5: (
        "#..x#.....#.3.#####",
        ".....#.2..#...#....",
        "..#..#....#.c.#....",
        "..#.###..##...|..*.",
        "#.#..1....+.###....",
        "#.##...#..+.b.#.x..",
        "..n###.#...####....",
        "s....a.#.#...x#....",
        "....##...#....#####",
    ),
    6: (
        "...###..b...#######",
        "sn.+...#....###....",
        "...#.#.2.###..#....",
        "##+#x##+##....#....",
        "...#####+++3.c#....",
        "..1..##+##....|..*.",
        ".....++...##+##....",
        "..a..##..x#...#.x..",
        "##...##...+...#####",
    ),
    7: (
        "...##...##...x#####",
        "..b..+..##...##.x..",
        ".2.#.#..+..c..|....",
        "#+##.#.s##.#..#..*.",
        "...#.#.n##.##.#....",
        "...+...##...3.#....",
        "##+#.#....#...#....",
        "..1..###+####.#....",
        "x...a#........#####",
    ),
    8: (
        "##..a.#..c..#######",
        "#.....#.....x##....",
        "#..1..+...3..##....",
        "#+###.#.####+##....",
        "sn...+++.x.+..|..*.",
        "..###.#+###..##....",
        ".+....#....+..#.x..",
        "#..2..+..b.#..#....",
        "##...###..##..#####",
    ),
}

# A guide, a place to restore, a short briefing and the names on the field map.
GUIDES = {
    3: ("Poppy", "grove", "Wake the roots with a little seed arithmetic.", ("Birch", "Elm", "Willow")),
    4: ("Marin", "shell", "Echo the notes the sea plays on each shell.", ("Foam", "Wave", "Pearl")),
    5: ("Sol", "mirror", "The next number in each pattern will turn the mirrors.", ("Dawn", "Noon", "Dusk")),
    6: ("Brass", "kiln", "Balance the heat in the kilns with the two valves.", ("Copper", "Iron", "Gold")),
    7: ("Tick", "dial", "Set the clocks to the hour shown in each riddle.", ("Hour", "Minute", "Second")),
    8: ("Lumi", "star", "Bind the last three stars with all you have learned.", ("Hope", "Truth", "Grace")),
}

ENEMIES = {
    3: (("Sprig cap",76,10), ("Petal moth",95,12), ("Briar owl",112,14), ("Elder stag",159,17)),
    4: (("Tide crab",102,13), ("Reef ray",122,15), ("Pearl squid",146,17), ("Sea dragon",199,20)),
    5: (("Dune scarab",126,15), ("Sand asp",151,18), ("Sun jackal",178,20), ("Gilded sphinx",240,23)),
    6: (("Coal pup",150,18), ("Flare bird",178,21), ("Iron brute",210,23), ("Forge giant",281,26)),
    7: (("Cog mite",175,21), ("Brass wing",207,23), ("Hour mage",242,26), ("Clock baron",322,29)),
    8: (("Halo wisp",200,24), ("Cloud lion",236,26), ("Star knight",274,29), ("Dawn seraph",363,32)),
}

# Numeric answers, echo phrases (keys 1-4) and heat puzzles (target, increase, decrease).
PUZZLES = {
    3: (
        ("Seeds in a row", "4 rows of 6 seeds. How many seeds?", 24, "Add four groups of six."),
        ("Hungry sparrows", "5 × 9 seeds, then 12 are eaten.", 33, "Start with 45 and take away 12."),
        ("Share the harvest", "Split 84 seeds across 7 beds.", 12, "How many sevens make 84?"),
    ),
    4: (("The ebb", "1321"), ("High tide", "24132"), ("Moon tide", "314224")),
    5: (
        ("Trace the sun", "3,   7,   11,   15,   ?", 19, "Add four at every step."),
        ("Reflected light", "5,   10,   20,   40,   ?", 80, "Each value doubles."),
        ("Temple stairs", "1,   4,   9,   16,   25,   ?", 36, "These are squares. Multiply six by itself."),
    ),
    6: (("Temper copper", 11, 4, 1), ("Fold the iron", 13, 5, 2), ("Cast the bell", 16, 7, 3)),
    7: (
        ("A late train", "9 o'clock plus 5 hours", 2, "Count on a 12-hour clock. After 12 comes 1."),
        ("Turn back time", "3 o'clock minus 7 hours", 8, "Step back through 12 and continue to 11."),
        ("The long night", "11 o'clock plus 27 hours", 2, "A full day leaves 3 more hours to add."),
    ),
    8: (
        ("Song of home", "4132124"),
        ("Forge the clapper", 19, 8, 5),
        ("The eighth chime", "8 × ? + 12 = 108", 12, "Remove 12, then divide by eight."),
    ),
}

