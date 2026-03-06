from battle import *

dratini = MainPokemon(
    "Dratini",
    25,
    [
        Berry("Oran Berry", 10),
        Berry("Cheri Berry", 5),
    ],
)
charmander = SupportPokemon("Charmander", 15, None)
challenger_team = ChallengerTeam(dratini, charmander)

pikachu = MainPokemon(
    "Pikachu",
    30,
    [
        Berry("Sitrus Berry", 15),
    ],
)
magikarp = SuperSupportPokemon("Magikarp", 10, None)
leader_team = LeaderTeam(pikachu, magikarp)


g = Game(challenger_team, leader_team)
g.run()

