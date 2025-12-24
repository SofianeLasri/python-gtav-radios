import os
import random
import re
import time
import vlc
import config


def get_files_by_regex(folder_to_scan: str, regex: str) -> list[str]:
    # We will firstly scan for folders, and then for inside those folders
    # for files. We will return a list of files that match the regex.
    compiled_regex: re.Pattern[str] = re.compile(regex)
    audio_files: list[str] = []
    for folder in os.listdir(folder_to_scan):
        folder_path: str = folder_to_scan + "/" + folder
        if compiled_regex.match(folder) and os.path.isdir(folder_path):

            # We will now scan the folder for files
            for file in os.listdir(folder_path):
                if file.endswith(config.filesExtension):
                    audio_files.append(folder_to_scan + "/" + folder + "/" + file)

    return audio_files


def play_sound(sound_file: str) -> None:
    if config.debug:
        print("Playing: " + sound_file)

    # We will play the sound file
    player: vlc.MediaPlayer = vlc.MediaPlayer(sound_file)
    player.audio_set_volume(config.volume)
    player.play()

    # We will wait for the sound to finish
    ended: int = 6
    current_state: int = player.get_state()
    while current_state != ended:
        current_state = player.get_state()

    if config.debug:
        print("Done playing: " + sound_file)


def get_music_intro_files(files_path: str, music_name: str) -> list[str]:
    regex: re.Pattern[str] = re.compile(config.musicIntro.replace("REPLACEMEWITHMUSICTITLE", music_name.upper()))
    audio_files: list[str] = []
    files_path = files_path + "/" + config.introFolder

    for file in os.listdir(files_path):
        if regex.match(file):
            if file.endswith(config.filesExtension):
                audio_files.append(files_path + "/" + file)

    return audio_files


def play_sound_with_delayed_second_sound(first_sound: str, second_sound: str) -> None:
    delay: int = random.randint(config.musicMinIntroDelay, config.musicMaxIntroDelay)

    if config.debug:
        print("Playing: " + first_sound + " and " + second_sound + " with a delay of " + str(delay) + " seconds")

    instances: list[vlc.Instance] = [vlc.Instance(), vlc.Instance()]
    players: list[vlc.MediaPlayer] = [instances[0].media_player_new(), instances[1].media_player_new()]

    # We set the first sound
    players[0].set_media(instances[0].media_new(first_sound))

    # We set the second sound
    players[1].set_media(instances[1].media_new(second_sound))

    # We will play the first sound
    players[0].audio_set_volume(config.volume)
    players[0].play()

    # We wait
    time.sleep(delay)

    # We will play the second sound
    players[1].play()

    # We lower the volume of the first sound
    # players[0].audio_set_volume(50)
    # players[1].audio_set_volume(100)

    # We will wait for the second sound to finish
    ended: int = 6
    current_state: int = players[1].get_state()
    while current_state != ended:
        current_state = players[1].get_state()

    if config.debug:
        print("Done playing Intro: " + second_sound)

    # We will now raise the volume of the first sound
    players[0].audio_set_volume(config.volume)

    # We will wait for the first sound to finish
    current_state = players[0].get_state()
    while current_state != ended:
        current_state = players[0].get_state()

    if config.debug:
        print("Done playing Music: " + first_sound)
