FH2 TrackLoader
===============

Custom tracks for Forza Horizon 2 (Azimuth), beside the mainland and Storm
Island. The game's files are never touched.

Project page and source: https://github.com/Trinculo54/FH2-TrackLoader

This text ships in the release zip as README.txt. It is a placeholder until
the first merged release, and must stay in step with README.md.


Requirements
~~~~~~~~~~~~

  A 64-bit Windows PC with Forza Horizon 2 running through Azimuth. This
  archive includes the FH2 Mod Platform 2.10.0 files; the loader requires
  platform 2.9.0 or newer. If you also use Extra Options' own car mods,
  update Extra Options to 0.6.1 or newer. The game must be offline.


Install
~~~~~~~

  Close the game. Extract the whole archive into the folder containing
  azimuth.exe, keeping the included folder structure. Allow fh2-mods to merge.
  The files are:

       d3dcompiler_47.dll            next to azimuth.exe
       DWrite.dll                    next to azimuth.exe
       fh2-mods\TrackLoader.dll

  Track packs are not included. Install a supported pack under
  fh2-mods\CustomTracks\<Name>\. Do not install TrackLoader.dll and
  TrackLoaderCPS.dll together; they are alternative builds.


Driving to a track and back
~~~~~~~~~~~~~~~~~~~~~~~~~~~

  Start FH2 offline and open Pause > MODS > YOUR MODS > TrackLoader. Open its
  Tracks page, select an enabled experimental track and press A. Close the
  menus to travel. To return, choose Airport on the Tracks page, press A and
  close the menus.

  Experimental tracks are not general-purpose or career-safe. Back up saves
  and use a test install. The loader has a sanitiser intended to make saves
  taken on Dunsfold resume at the mainland Airport, but this save/restart
  path and career/profile compatibility have not been verified. Do not
  assume other packs have the same behaviour.


Settings
~~~~~~~~

  Track packs carry their own track.ini manifest. Format 1 supports the track
  identity, media and visit catalogues, registration SQL, arrival pose,
  optional time/weather and pause-map settings. The complete specification
  is maintained at:
  https://github.com/Trinculo54/FH2-TrackLoader/blob/main/docs/track-format.md

  TrackLoader.ini contains advanced debug switches. Leave its defaults
  unchanged unless a track author asks you to change them; save-related
  options can affect how native saves are handled.


Uninstall
~~~~~~~~~

  Close the game and move fh2-mods\TrackLoader.dll out of fh2-mods. Remove
  custom track folders separately if you no longer want them. The root
  DWrite.dll and d3dcompiler_47.dll belong to the shared FH2 Mod Platform;
  leave them in place if another installed mod uses that platform. Do not
  delete your saves or the whole fh2-mods folder to remove TrackLoader alone.
