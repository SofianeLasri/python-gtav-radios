import os
import random
from typing import Literal

import config
import defs

TrackType = Literal["music", "ad", "news", "monoSolo"]


class Radio:
    radio_path: str = ""
    ads_path: str = ""
    news_path: str = ""
    radio_name: str = ""
    ids: list[str] = []
    mono_solos: list[str] = []
    generals: list[str] = []
    musics: list[str] = []
    ads: list[str] = []
    news: list[str] = []
    played_ads: list[str] = []
    played_news: list[str] = []
    played_musics: list[str] = []
    played_mono_solos: list[str] = []

    def __init__(self, radio_name: str) -> None:
        self.radio_path = os.getcwd() + "/" + radio_name
        self.ads_path = os.getcwd() + "/radio-adverts"
        self.news_path = os.getcwd() + "/radio-news"
        self.radio_name = radio_name
        print("Playing: " + self.radio_name)

        self.ids = defs.get_files_by_regex(self.radio_path, config.idPattern)
        self.mono_solos = defs.get_files_by_regex(self.radio_path, config.monoSoloPattern)
        self.generals = defs.get_files_by_regex(self.radio_path, config.generalPattern)
        self.musics = defs.get_files_by_regex(self.radio_path, config.musicPatten)
        self.ads = defs.get_files_by_regex(self.ads_path, ".*")
        self.news = defs.get_files_by_regex(self.news_path, ".*")

    def start_radio(self) -> None:
        while True:
            # Check if we will play an ad or news
            if random.random() < config.adsProbability:
                if config.debug:
                    print("Playing ads and news")
                self.play_ad_and_news()

            if config.debug:
                print("Playing music")
            self.play_music()

    def play_music(self) -> None:
        music: str = self.choose_random_unplayed_track("music")
        music_name: str = music.split("/")[-1].split(".")[0]

        # We choose random pattern
        pattern: list[str] = random.choice(config.musicPatterns).split(", ")

        if config.debug:
            print("Pattern: " + str(pattern))

        # We will now play the pattern
        for item in pattern:
            if item == "ID":
                defs.play_sound(random.choice(self.ids))
            elif item == "GENERAL":
                defs.play_sound(random.choice(self.generals))
            elif item == "MONO_SOLO":
                defs.play_sound(random.choice(self.mono_solos))
            elif item == "MUSIC":
                intro_files: list[str] = defs.get_music_intro_files(self.radio_path, music_name)
                if len(intro_files) > 0:
                    intro: str = random.choice(intro_files)
                    defs.play_sound_with_delayed_second_sound(music, intro)
                else:
                    defs.play_sound(music)

    def play_ad_and_news(self) -> None:
        # We choose random pattern
        pattern: list[str] = random.choice(config.adsAndNewsPatterns).split(", ")

        if config.debug:
            print("Pattern: " + str(pattern))

        # We will now play the pattern
        for item in pattern:
            if item == "AD":
                defs.play_sound(self.choose_random_unplayed_track("ad"))
            elif item == "NEWS":
                defs.play_sound(self.choose_random_unplayed_track("news"))
            elif item == "MONO_SOLO":
                defs.play_sound(self.choose_random_unplayed_track("monoSolo"))

    def choose_random_unplayed_track(self, track_type: TrackType) -> str:
        track_map: dict[TrackType, tuple[list[str], list[str]]] = {
            "music": (self.musics, self.played_musics),
            "ad": (self.ads, self.played_ads),
            "news": (self.news, self.played_news),
            "monoSolo": (self.mono_solos, self.played_mono_solos),
        }

        if track_type not in track_map:
            raise Exception("Invalid track type")

        tracks, played = track_map[track_type]

        if len(played) == len(tracks):
            played.clear()

        track: str = random.choice(tracks)
        while track in played:
            track = random.choice(tracks)
        played.append(track)

        return track


try:
    radio: Radio = Radio(config.radioStation)
    radio.start_radio()
except KeyboardInterrupt:
    print("Exiting...")
    exit(0)
