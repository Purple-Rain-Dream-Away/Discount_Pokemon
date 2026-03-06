# pyright: strict

from __future__ import annotations
from abc import ABC
from dataclasses import dataclass
from random import Random
from typing import Protocol

rng = Random(12)


@dataclass
class Berry:
    name: str
    hp_delta: int


type BerryBag = list[Berry]


def randpop[T](l: list[T]) -> T:
    assert l
    i = rng.randint(0, len(l) - 1)
    ans = l.pop(i)
    return ans


class Pokemon:
    def __init__(self, name: str, hp: int, berry_bag: BerryBag | None):
        self.name = name
        self.hp = hp
        self.__berry_bag = berry_bag

    @property
    def get_berry_bag(self) -> BerryBag | None:
        """
        Returns the Pokémon's berry bag. Should not raise an error.
        """
        return self.__berry_bag

    def gain_hp(self, delta: int) -> None:
        self.hp = max(0, self.hp + delta)

    def throw(self, target: Pokemon) -> None:
        if self.__berry_bag is not None and self.__berry_bag:
            b = randpop(self.__berry_bag)
            target.gain_hp(-b.hp_delta)

    def jumble(self):
        if self.__berry_bag:
            rng.shuffle(self.__berry_bag)

    def take_action(self, target: Pokemon):
        if self.hp > 0:
            print(self.name, "throw at", target.name)
            self.throw(target)


class MainPokemon(Pokemon):
    def __init__(self, name: str, hp: int, berry_bag: BerryBag):
        self.name = name
        self.hp = hp
        self.__berry_bag = berry_bag

    def throw(self, target: Pokemon) -> None:
        if self.__berry_bag:
            b = randpop(self.__berry_bag)
            target.gain_hp(-b.hp_delta)

    @property
    def get_berry_bag(self) -> BerryBag:
        # if not self.__berry_bag:
        if self.__berry_bag is None: 
            raise RuntimeError("Main Pokémon cannot have an empty berry bag.")

        return self.__berry_bag


class GreedyPokemon(MainPokemon):
    """
    Bag should never be changed.
    """

    def throw(self, target: Pokemon) -> None:
        pass


class SupportPokemon(Pokemon):
    def __init__(self, name: str, hp: int, berry_bag: BerryBag | None):
        super().__init__(name, hp, berry_bag)

    def eat_from_berry_bag_of(self, target: Pokemon):
        """
        Eats up to one berry from the `target`.
        """
        if target.get_berry_bag:
            self.gain_hp(randpop(target.get_berry_bag).hp_delta)

    def take_action(self, target: Pokemon):
        if self.hp > 0:
            if rng.randint(0, 1) == 0:
                self.throw(target)
                print(self.name, "throw at", target.name)
            else:
                self.eat_from_berry_bag_of(target)
                print(self.name, "eat from", target.name)


class SuperSupportPokemon(SupportPokemon):
    def eat_from_berry_bag_of(self, target: Pokemon):
        """
        Eats up to two berries at once from the `target`.
        """
        if target.get_berry_bag:
            self.gain_hp(randpop(target.get_berry_bag).hp_delta)
        if target.get_berry_bag:
            self.gain_hp(randpop(target.get_berry_bag).hp_delta)


class PokemonTeam(ABC):
    def __init__(self, m: MainPokemon, s: SupportPokemon) -> None:
        super().__init__()
        self.m = m
        self.s = s
        self._list_pokemon: list[Pokemon] = [self.m, self.s]
    

    def list_pokemon(self) -> list[Pokemon]:
        return self._list_pokemon


class ChallengerTeam(PokemonTeam): 
    def __init__(self, m: MainPokemon, s: SupportPokemon) -> None:
        super().__init__(m, s) 


class LeaderTeam(PokemonTeam):
    def __init__(self, m: MainPokemon, s: SuperSupportPokemon) -> None:
        self.m = m
        self.s = s
        self._list_pokemon: list[Pokemon] = [self.m, self.s]

class GeneralTeam(Protocol):
    def list_pokemon(self) -> list[Pokemon]:
        ...

class TeamPrinter:
    def print_team(self, l: GeneralTeam) -> None:
        for p in l.list_pokemon():
            print(f"{p.name} {p.hp}, {p.get_berry_bag}")
        print() 

class Game:
    def __init__(self, team_1: ChallengerTeam, team_2: LeaderTeam):
        self.chall_team: ChallengerTeam = team_1 
        # self.chall_team_pok: list[Pokemon] = self.chall_team.list_pokemon() 
        self.lead_team: LeaderTeam = team_2 
        # self.lead_team_pok: list[Pokemon] = self.lead_team.list_pokemon() 
        self.team_list: list[PokemonTeam] = [self.chall_team, self.lead_team]
        # self.bag_list: list[BerryBag | None] = [
        #     pok.get_berry_bag 
        #     for team in self.team_list 
        #     for pok in team.list_pokemon()
        # ]

        self.printer: TeamPrinter = TeamPrinter() 
        self.turn: int = 0
    
    def run(self):
        printer: TeamPrinter = self.printer
        while not self.is_game_over(): 
            printer.print_team(self.chall_team)
            printer.print_team(self.lead_team)
            # pok_choice: int = rng.randint(0, 1)
            enemy_index: int = 1 if self.turn == 0 else 0 
            # Choose a random target from the enemy's list of pokemon 
            target: Pokemon = rng.choice(self.team_list[enemy_index].list_pokemon())
            # Choose a random pokemon from your team then make it take action 
            rng.choice(self.team_list[self.turn].list_pokemon()).take_action(target) 

            self.remove_dead(target, enemy_index)
            self.change_turn() 
            
    def change_turn(self):
        self.turn = (self.turn + 1) % 2
    
    def is_game_over(self):
        bags_empty: bool = True 
        bags: list[BerryBag | None] = [pok.get_berry_bag for team in self.team_list for pok in team.list_pokemon()]
        for bag in bags:
            if bag != [] and bag is not None:
                bags_empty = False 
        if bags_empty:
            print("No one wins...")
        return bags_empty 
    
    def remove_dead(self, target: MainPokemon | SupportPokemon, team_index: int):
        if target.hp <= 0:
            self.team_list[team_index]._list_pokemon.remove(target)
