# Sortovia (formerly Kodi Sorter) – version history

Newest first. Each line says what the update changed for you.

## 2.36 – Find duplicate songs in your playlists

- **2.36.0** (not yet checked on an Xbox)
  - New: My playlists has a Find duplicates button, for all your lists or just the one you opened. It shows songs that are in the same playlist twice, with artist, album, length and where each copy sits.
  - Only the same recording counts. Remixes, edits, live and sped up versions are left alone.
  - You tick the copies to remove, then confirm. Nothing is removed before that, and one copy always stays.
  - Removing works for Spotify and TIDAL playlists you own. It needs Sortovia Helper 0.1.42 on your phone: open it, go to Music accounts and tap "Let Sortovia remove Spotify duplicates" (or TIDAL) once. For Deezer you get the list, but have to remove songs in Deezer itself.
  - New: when you search for music, a Sources button lets you tick which places to search. Sortovia remembers your choice. The Torrents, YouTube and both buttons now show only for video.
  - Fixed: every song in My playlists > Songs not found now names the playlists it's missing from. Songs already on the list get their names the next time you open My playlists.
  - Fixed: Songs not found listed a song twice when two playlists had it from different albums. It's now one row with all its playlists. Remixes and other versions stay separate.
  - Fixed: pressing Y or X on a button at the bottom of My playlists could stop Sortovia with an error.

## 2.35 – Auto-pick takes episodes out of season packs

- **2.35.3** (not yet checked on an Xbox)
  - Fixed: My playlists > Songs not found lost songs that were still missing. A song you looked for now stays there until it's really in your music library, or you clear the list. That includes songs you left unticked, songs whose download failed and was removed from Downloads, and songs that were sent but never came.
  - Fixed: when two searches finished while Sortovia was closed, the second one replaced the songs the first had found. Now both are kept for you to check.
  - Songs lost from the list by older versions come back once, the first time your phone and Kodi's library both answer. Sortovia didn't keep a note of which songs you had ticked back then, so a few you never asked for may be listed too.
  - The Songs not found row also says how many songs are still on the way.

- **2.35.2** (not yet checked on an Xbox)
  - Fixed: when a torrent Auto-pick sent to BiglyBT turned out to have nobody sharing it, or BiglyBT never listed it, it could stay marked "Sent to BiglyBT" and nothing else happened. Auto-pick now moves on to another version by itself.
  - Fixed: Auto-pick no longer picks a torrent that already failed.
  - Rows already stuck this way are searched again once when you open the Downloads list. If nothing else is found, the row says the episode never arrived and offers Try again.

- **2.35.1** (not yet checked on an Xbox)
  - Fixed: Auto-pick rows on the Downloads list now go away once the episode is in your library, however they ended, including old ones. They can take a few seconds to disappear after you open the list.
  - New: A row for an episode that never arrived now offers Try again, which searches for it afresh. You can still take any row off the list yourself.
- **2.35.0** (not yet checked on an Xbox)
  - New: Auto-pick also searches for the whole season, so an episode that is only shared inside a season pack can be found.
  - Changed: Auto-pick tries single episodes first, then season packs if the singles fail.
  - New: When Auto-pick sends a season pack to BiglyBT, only the episodes you're missing download, not the whole season. Torrents you added yourself are left as they are.

## 2.34 – Watch a torrent while it downloads

- **2.34.1** (not yet checked on an Xbox)
  - Fixed: Downloads whose videos sit in subfolders (season packs, extras) were treated as empty and left on the phone. They are now moved.
  - Changed: Searches leave out "Original Mix", which could hide every result.
  - Fixed: Auto-pick could say "Sent to BiglyBT" and stop watching when nothing had downloaded yet. It now keeps watching until the episode has really arrived, and tries another release if it gets stuck.

- **2.34.0** (not yet checked on an Xbox)
  - New: "Play now (downloads it in order)" for videos still downloading in BiglyBT on your phone. MKV files play from the start; some MP4 files must finish first, and it says why.

## 2.33 – Play while downloading, safer tidying, music details

- **2.33.3**
  - Fixed: "Free on this Xbox" could say zero when there was space.
  - Fixed: a file with % in its name was reported as tidied when it wasn't, so you were asked to tidy again and again.
  - Updating saved lists after a tidy is much quicker and shows one overall count.

- **2.33.2**
  - Fixed: after an update, Free up space could show sizes saved by the old version. It now measures again.
  - Fixed: "Move artwork to the drive" could find nothing and show no result. It now says no pictures were found and offers to measure again.

- **2.33.1**
  - Fixed: Free up space listed your artwork but gave no way to move it. It now offers "Move artwork to the drive" when the Xbox holds some.
  - Free up space now says how much artwork is on the Xbox and how much is on the drive.
  - Fixed: the progress bar started partway and stayed still. It now shows Step 1 of 2 (finding) and Step 2 of 2 (measuring).

- **2.33.0** (not yet checked on an Xbox; update the Sortovia app and the Helper's Python part too)
  - New: "Play now" on videos that are still downloading (Real-Debrid and YouTube).
  - New: Rapidgator, MEGA and other file-host links download through Real-Debrid.
  - New: more torrent search sources, and YouTube Movies (YTS) search works again.
  - New: opening a music search result shows album, year, length, cover and more.
  - New: films are checked for being cut short before they go in the library. Doubtful ones are held under Tidy > Tidy video > Held back videos.
  - New: a broken copy never replaces a good one, and replacing always asks first.
  - New: "Bring back missing files" restores movies, music, comics and tutorials too, and can delete spare copies that are safe to lose.
  - New: "This is a TV episode" in a movie's menu.
  - Changed: one _Unpacked folder inside _Sortovia; Tidy Sortovia's folders moves the old ones there.
  - Changed: Kodi's old artwork can move off the Xbox to your drive (Free up space).
  - Changed: tidying and other long jobs run in the background with progress; buttons with more choices are listed first and fit better.
  - Fixed: tidying could sit at 99% and seem frozen; leftovers could stay in _Sortovia temp.
  - Fixed: downloads could say "downloading" forever, or vanish, when BiglyBT or the VPN got in the way.
  - Fixed: playlists now count songs you already have without being opened, and search finds songs whose listing has extra words or misspellings.

## 2.32 – Back goes back one step, moving progress bars

- **2.32.0** (not yet checked on an Xbox; update the Sortovia Helper app and its Python part too)
  - Fixed: pressing B could throw you right out of what you were doing. It now goes back one step, including in Free up space, the welcome screens, Real-Debrid questions, search results, tags and settings questions.
  - Fixed: progress bars sat still during slow steps. They now move so you can see Sortovia is still working.
  - Measuring what's on this device's storage now happens in the background, and so does marking things watched.
  - New: Tidy Sortovia's folders gathers Sortovia's folders into one _Sortovia folder on your drive.
  - Whole songs and old undo copies no longer take up room on the Xbox's own storage.
  - Saved information and undo history no longer grow without limit, and Sortovia stops with a message if the drive is full.
  - Get lyrics: handles songs that can't be tagged and old MP3s better, shows totals, retries once and stops if the disk is full.

## 2.31 – Keep the Xbox's own storage free

- **2.31.0** (not yet checked on an Xbox)
  - Fixed: the copies Sortovia saves so you can undo lyrics and tag changes filled up the Xbox's small storage. New undo copies now go to your drive, in one folder called _Sortovia.
  - Big temporary files go to that same _Sortovia folder on your drive.
  - New: Free up space lists everything on the Xbox's own storage with its size, including older undo copies you can delete. Deleting them means those older changes can't be undone.
  - Jobs that save undo copies now ask you to plug in your drive if it isn't there.

## 2.30 – Tidier music, better MP3 copies, clearer menus

- **2.30.0** (update the Sortovia Helper app and its Python part too)
  - New: Edit tags opens on a page of choices with your Music library already picked. Auto tag looks a folder up online and changes only what you tick.
  - New: Check music quality lists your songs by file type and by low bitrate, and can make a playlist from any group so you can hunt for better copies.
  - New: Songs under each artist splits joined artist names across your library. Nothing changes until you tick it.
  - New: Tidy all lets you tick which steps run, and Keep everything tidy can do them for new downloads.
  - New: MP3 copies can go to the phone, an SD card or a folder you choose. They take lyrics files along, keep extra tags where DJ software looks, and can use the older ID3 2.3 tags.
  - New: More music download settings (SoundCloud limit and quality, timed lyrics on or off).
  - New: A failed song now gets its next best version by itself, and holding it can search other places.
  - Changed: Long jobs now run in the background. A setting brings back the full progress screen.
  - Changed: Menu text wraps instead of being cut off, actions and switches say what they will do first, and Sort music packs is no longer under Settings.
  - Fixed: the cursor could jump back on the Home screen, so Settings was hard to select.
  - Fixed: the phone helper could say there was no SD card when there was one.

## 2.29 – The right song for your playlists, and lyrics

- **2.29.0** (update the Sortovia Helper app and its Python part too)
  - New: Lyrics. New downloads get them saved into the song, timed for singing along when LRCLIB has that. For songs you already have, hold one (or an album or artist) and choose "Get lyrics (Sortovia)", or use Tidy music > Get lyrics for the whole library. It can be undone.
  - New: Hold a song, album, artist or folder in Kodi's music screens to add it to a playlist.
  - New: "Get this playlist" lets you choose: best place for each song, YouTube only, YouTube Music only, SoundCloud only, TIDAL only, torrents only, no torrents, or just show me the results.
  - New: If a song is nowhere, you're shown where its artist has music.
  - Changed: A playlist song is searched by its artists and title together, and a result must have the title's words. Misspelled artist names are forgiven, and the song keeps your playlist's artist names.
  - Changed: Pressing X on a playlist song also lists YouTube, YouTube Music and SoundCloud versions. If a download fails or is protected, the next best one is taken.
  - Changed: Torrents show how many are sharing them, and ones with few or none no longer come first.
  - Changed: New songs list each artist separately, so a song by three artists shows under all three, and carry fuller details (album, date, track number).
  - Fixed: A long list of results could stop before its last row.
  - Fixed: A playlist's song count didn't say when a song was listed twice.

## 2.28 – Listen first, and tidy in the background

- **2.28.7** (update the Sortovia Helper app's Python part too)
  - Fixed: A downloaded song with ";" in its name never reached your library. The phone now names files without it, including ones already there.
  - Fixed: A song that finished on the phone but isn't in the library after an hour was silently left out of the playlist. It's now named, and you can get it again.
  - Changed: When songs are left out, the list says why: in the library, on the way, still on the phone or listed twice.
- **2.28.6**
  - New: Before a music or playlist-song search, choose where to look: Everywhere, TIDAL (when signed in), YouTube, SoundCloud or Torrents. Change it with "Look in" on the results page.
  - Fixed: SoundCloud is now searched along with the others, not only when nothing else had the song.
  - Changed: Music results are closest first, and TIDAL, YouTube and SoundCloud take turns among equally close ones. For a playlist song, different songs are left out and the song itself comes before torrents.
  - Changed: A torrent that didn't work before is marked, put last and never ticked for you.
- **2.28.5**
  - Fixed: Pressing X on a playlist song could show only TIDAL versions. The list now has versions from each place that found the song.
  - Changed: That list is in order of how close each one is to your song, and different songs are left out.
  - Fixed: Songs with nothing close stay in the list to check, so you can press X and search for them.
  - Fixed: Search with other words now includes SoundCloud.
  - New: Look on SoundCloud, in the same list, finds SoundCloud versions of any song.
- **2.28.4** (update the Sortovia Helper app's Python part too)
  - New: SoundCloud is checked last, for songs nothing else has. Previews, locked songs and songs that need a sign-in are skipped.
  - Changed: Songs with "Original Mix", "Radio Edit", "feat." or "with" in the title are matched better.
  - Changed: The log names each playlist song that wasn't found, and where Sortovia looked.
- **2.28.3** (update the Sortovia Helper app too)
  - Changed: A soundtrack or score with 3 or more songs now always stays in Soundtracks. When one artist made it, their name is the album artist. On 10 or more songs, one in ten may be someone else's.
  - New: Playlists show how many of their songs are already in your library.
  - Fixed: Colour codes no longer show in lists.
  - New: New MP3, FLAC and M4A songs get Remixed by filled in automatically when it's clear.
  - Fixed: The helper app's sign-in buttons show when you're signed in, and no longer when the sign-in has expired.
- **2.28.2** (update the Sortovia Helper app's Python part too)
  - Fixed: Some YouTube songs failed with "No such file or directory". It happened when the new name differed only in capital letters.
  - Fixed: After Fix artists and soundtracks, Sortovia could say songs were missing when it had only removed songs listed twice.
- **2.28.1** (update the Sortovia Helper app's Python part too)
  - Fixed: Fix artists and soundtracks put songs under Various Artists or Soundtracks when their artist was known. With one or two songs from an album, each now goes under its own artist. An album or soundtrack by one artist goes under that artist. Run it again to put songs back.
  - Fixed: Names with periods for spaces, such as The.Paper.Lamps.Band, are now found by Album folder names and Tidy all. Real periods stay.
  - Fixed: YouTube songs took a long time to start, and a stuck download could hold its place forever.
  - Changed: Similar artists is now called Similar, next to Discover. Pages use more of the right side of the screen.
  - Changed: B stops a song you're previewing. Previews load in the background, so the buttons should keep working.
- **2.28.0** (update the Sortovia Helper app's Python part too)
  - New: A small Play button on songs in the search results, and one before Download, so you can hear a song first.
  - New: Similar artists on the Search page, for the artist you searched for or type in.
  - New: Pick how many download at a time from TIDAL, YouTube Music and YouTube: Downloads > Limits, or Settings > Music downloads.
  - New: The tidy tools run in the background. When one needs an answer, pick it again to see its question.
  - New: My playlists shows which ones are downloaded with nothing new since.
  - Changed: Torrents with 5 seeders or fewer are checked before they stay in BiglyBT. Ones nobody shares are taken off, and you're told.
  - Changed: Lists of songs to fix are grouped by album, with what changes in green.
  - Fixed: A search after Discover showed nothing until My playlists was opened.
  - Fixed: Albums with guest artists could end up under Various Artists. Run Fix artists and soundtracks for ones you already have.

## 2.27 – MP3 copies on your phone

- **2.27.0**
  - New: DJ and playlists > MP3 copies on the phone. Puts your whole Music folder on the phone's SD card as MP3s (320 kbps), in Music/Sortovia MP3, with their tags, covers and your playlists. Your own files aren't changed.
  - It runs in the background, picks up where it stopped, and adds new or changed songs later by itself. Needs the Sortovia Helper app on the phone.

## 2.26 – Year in front, and phone tags for FLAC

- **2.26.0**
  - New: Get tags from the phone now writes key, tempo, energy and genre into FLAC and M4A files too, not only MP3s. Undo the last tag edit puts the old ones back.
  - Changed: New albums are saved with the year in front (2017 - Harbor) unless you chose another way under Album folder names. If the songs have no date, it's looked up online.
  - Fixed: Songs of one new album with different years could be split into several folders.

## 2.25 – Tidy all

- **2.25.0**
  - New: Library > Tidy the library > Tidy music > Tidy all. Runs Fix music names, Fix artists and soundtracks, Sort music packs, Album folder names and Fill in Remixed by one after another. See each list first, or let it do them all and read the summary. It stops if anything goes wrong.
  - New: When an album folder loses its full date (2017.10.20 - Harbor becomes 2017 - Harbor), the full date is saved in its songs first. If it can't be saved, the folder keeps its name.
  - Changed: Tidy the library has two buttons, Tidy video and Tidy music, with everything else under them.

## 2.24 – Remixed by

- **2.24.0**
  - New: Library > Tidy the library > Tidy music > Fill in Remixed by. Finds every song whose title names its remixer, like Harbor (Ann Remix), and puts the name in the song's Remixed by tag. It shows the list first, and Edit tags can undo it. A plain (Remix) or (Radio Edit) is left alone.

## 2.23 – Artists, Various Artists and soundtracks

- **2.23.1**
  - Fixed: Fix artists and soundtracks moved an artist's own remix albums to Various Artists when their tags said so. An album with the same artist on every song now stays with that artist, whoever remixed it.
- **2.23.0**
  - New: Library > Tidy the library > Tidy music > Fix artists and soundtracks. Songs listed under a web address go to their real artist, VA and Various become Various Artists, and soundtracks get their own place under Soundtracks. It shows the plan first, and the old tags can be put back.
  - New: Album folder names can look up missing dates online, all at once or one album at a time. You can still type them.
  - Changed: Fix music names, Fix artists and soundtracks, Sort music packs and Album folder names are together under Tidy music, in the order to run them.
  - Changed: New music follows the same rules when it's sorted.

## 2.22 – Album folder names

- **2.22.0**
  - New: Library > Tidy the library > Album folder names. Pick how album folders look: Harbor, 2017 - Harbor, 2017.10.20 - Harbor or Harbor (2017). Sortovia shows every new name, then renames them all to match. Add dates to albums that have none, and new music follows the same format.
  - New: On a TIDAL artist's page, albums and singles have a tick box. Y ticks an album and A opens it; A or Y ticks a single. Download the ticked gets their songs, without the ones you already have.
  - New: Sort music packs also takes albums out of folders like Albums, EP and Singles inside an artist, with their pictures.
  - Fixed: A TIDAL single showed twice on an artist's page, as a single and as a song. Now it's only the song.
  - Fixed: Updating the music library could sit at 55% for 3 minutes when Kodi was adding other music at the same time. It now says it's waiting, then carries on.
  - Fixed: When a BiglyBT pack finished, unfinished pieces of files you hadn't selected moved along with it. They're removed first now.

## 2.21 – Artists and albums in Search

- **2.21.2**
  - New: While music plays, the song and artist show at the top of Home, Search, Downloads and the menu pages.
  - Fixed: The Y button did nothing in Sortovia while music was playing, so you couldn't tick anything. Kodi was taking it for its music screen.
  - Fixed: On Search, the My playlists button covered part of the results count. It's now the same width and colour as the Search button.
- **2.21.1**
  - Fixed: Library > Tidy the library > Fix music folder names left codes like %20 in the names of the songs themselves. It's now called Fix music names and does folders and songs.
  - Fixed: Episodes that finished in BiglyBT inside a bigger pack stayed on the phone when BiglyBT saved them to a folder you picked. They move to the Xbox again.
  - New: Fix music names also lists the .rar, .zip and .7z files in your Music folder that still need unpacking.
  - Fixed: Sort music packs made an artist called "Ann - Complete" from a folder like "Ann - Complete Discography". It's now just Ann, and songs get clean names when they move. Fix music names puts songs from an "Ann - Complete" folder in with the rest of Ann.
- **2.21.0**
  - New: With TIDAL downloads on your phone, Search lists matching artists and albums on top. Press A on an artist to see their best-known songs, albums and singles, or on an album to see its songs. Tick all picks every song you don't have yet, and Back returns to the results.
  - New: Songs from TIDAL also show up when no category is ticked, or when Music is ticked with others. Next 100 brings up more of them.
  - New: Search marks songs from TIDAL that are in your library or already downloading.
  - Fixed: Library > Tidy the library > Fix music folder names said it was done, but folders with codes like %2C%20 kept their songs and stayed. The songs now move and the old folder goes. A folder that can't be opened is reported and left alone.
  - Fixed: Sort music packs asked you to fix tags when it hadn't found any songs. It now fixes folder names with codes in them first, and offers to remove pack folders that are empty.

## 2.20 – Music packs sorted into albums
- **2.20.1**
  - New: Settings > Music downloads holds the song quality, lyrics and music packs. YouTube keeps only its video quality. Look has moved into General settings.
  - Fixed: Downloads called every song YouTube, wherever it came from.
- **2.20.0**
  - New: Library > Tidy the library > Sort music packs. Discographies and megapacks in your Music folder are taken apart: each album goes to its artist, and songs without an album to the artist's Singles. You see the whole plan before anything moves. Second copies go to _Replaced, a pack's pictures and notes to _Unpacked, and the empty folders are removed.

## 2.19 – Your playlists in Kodi
- **2.19.1**
  - Fixed: new songs moved to the Xbox but didn't show up in Kodi's music library when the Music folder wasn't one of Kodi's own music sources. Songs missed before are added too.
  - Fixed: Fix music folder names left the old, empty folders behind on the Xbox. Run it again to remove the ones left before.
- **2.19.0** (MP3 for songs needs Sortovia Helper 0.1.34)
  - New: when you get songs from a playlist, Sortovia makes a Kodi playlist of it (Music > Playlists), in the same order. Songs join it by themselves as they reach your music library.
  - New: a song that is in your library already, or on its way, isn't downloaded again. Every playlist it's on uses the same file.
  - Songs you add to or take out of one of these Kodi playlists stay that way. Delete the playlist in Kodi and Sortovia stops keeping it.
  - New: the list of songs to check has two lines for each song, so the full name of what was found shows, with who it's by and its length.
  - New: press X on a song in that list to see the other versions found and pick the right one, or to search with other words.
  - New: songs from YouTube can be saved as MP3 (Settings > YouTube > Download quality).

## 2.18 – A quality setting for songs
- **2.18.1** (needs Sortovia Helper 0.1.32 or newer for the new settings)
  - Fixed: songs from YouTube reached the Xbox's music without their artist and title being corrected.
  - New: the list of songs to check says YouTube Music or YouTube for each, not just YouTube.
  - New: when one of your music services was skipped, the search and the list say why.
- **2.18.0** (the new settings need Sortovia Helper 0.1.32)
  - New: Settings > YouTube > Download quality now has separate settings for songs and for videos, so choosing a video quality no longer changes how songs sound.
  - New: songs can be saved as Premium (256 kbps, needs YouTube Premium), Standard, Opus or Data saver.
  - New: videos can be saved at up to 1440p.
  - Changed: Get the ticked songs now offers "Best place for each song", "Torrents only" or "No torrents".
  - Fixed: a playlist song that is the very same recording is now ticked for you even when its listed length differs.

## 2.17 – Music searches use YouTube Music
- **2.17.0** (needs Sortovia Helper 0.1.31)
  - New: when you search for music only, songs from YouTube Music come first, marked YT MUSIC, with the artist and album shown. Ordinary YouTube videos follow.
  - New: playlist songs are looked up on YouTube Music first too, so more of them should match the real song instead of a video of it.
  - If YouTube Music can't be reached, YouTube is searched as before.

## 2.16 – Closest matches, lyrics and Spotify albums
- **2.16.0** (needs Sortovia Helper 0.1.30)
  - New: when no torrent or video fits a playlist song, the nearest YouTube video is offered as CLOSEST, with both lengths. It isn't ticked for you. Left unticked, the song goes to Songs not found. Songs saved this way say "closest match" in their comment tag.
  - New: lyrics for songs from YouTube. Turn it on under Settings > General settings > Music and movie data > Lyrics in songs. It's off to start with, because the artist and title are sent to lrclib.net.
  - New: Spotify album and song links can be pasted into Search, like playlist links.

## 2.15 – Any public Spotify playlist, and songs not found
- **2.15.0** (needs Sortovia Helper 0.1.29)
  - New: playlists made by Spotify itself, such as its charts and mixes for everyone, can be opened. Spotify shows only the first 100 songs of these.
  - New: paste a Spotify, TIDAL or Deezer playlist link into Search (or Paste a link) to see its songs. Public Spotify links work without signing in.
  - New: My playlists > Songs not found keeps the songs that couldn't be got and says why for each. Tick them and choose Try the ticked again. Songs leave the list once you have them.
  - Songs from YouTube now get their cover art, year and track number, and the album when the playlist didn't say. What's missing is looked up in Deezer's public catalogue, which is sent the artist and title.

## 2.14 – TIDAL and Deezer playlists
- **2.14.0**
  - New: My playlists also shows your playlists from TIDAL and Deezer. Connect them in the Sortovia Helper app (0.1.28) under Music accounts. Deezer only shares playlists set to public.
  - New: tick whole playlists with Y and choose Get the ticked playlists. Songs you already have are left out. Tick all does the whole list you're looking at.
  - A playlist opens on all its songs, and the ones you have say In your library. Up to 500 songs can be looked for at once, and more than 10 are looked for in the background.
  - Search on a playlist song looks at both torrents and YouTube. The torrent that fits is ticked for you, or the YouTube video if there's no torrent.
  - When only Music is ticked on Search, YouTube downloads are sound only. Your YouTube quality setting is left for videos and tutorials.
  - Fixed: the list of playlists and the songs in one stopped after the first six and didn't scroll.
  - Fixed: Y on a playlist, a song or a Discover row jumped to the search box instead of ticking it, and X on a playlist or song went to Downloads.
  - Fixed: songs downloaded from YouTube stayed on the phone. They now move into your music with the right artist and title, and Kodi adds them to its library.

## 2.13 – Get the songs in a playlist
- **2.13.1**
  - Fixed: after Sortovia updated itself while it was open, Search could fail to open and new buttons could be missing until you closed and opened it again. It now waits until the whole update is in.
  - New: RuTracker is a torrent source for music, music videos and Everything, with no account needed. Turn it off under Settings > Search sources.
  - Music > DJ and playlists > My playlists opens the playlists from your connected account (Spotify for now).
- **2.13.0**
  - New: tick songs in a playlist and choose Get the ticked songs. It looks for torrents, then YouTube, and shows you the list before anything is sent. Needs Sortovia Helper 0.1.25.

## 2.12 – Browse your Spotify playlists
- **2.12.0**
  - New: My playlists on the Search page shows your Spotify playlists, what's missing from your library, and searches for it.

## 2.11 – Spotify playlists and streamed trailers
- **2.11.0**
  - New: paste a Spotify playlist link, after signing in to Spotify in the Sortovia Helper app.
  - Trailers now stream instead of downloading first.
  - The auto picker can use releases with few seeders when nothing better exists, and finished picks say Done.

## 2.10 – Trailers from your phone
- **2.10.0**
  - New: the Trailer button in Discover now has your phone fetch the trailer and plays it from there, so no YouTube add-on is needed. Needs the updated Sortovia Helper app. The phone keeps only the latest trailer.

## 2.9 – Phone downloads vs your library
- **2.9.5**
  - Fixed: an auto-pick download handed to BiglyBT was never checked again. If it now makes no progress for your stuck time, it is removed and the next release is tried.
  - Finished auto-pick rows clear themselves after a day and no longer say "audio language not confirmed". A row stays if the wrong language was found.
  - Fixed: the move preview said unfinished downloads you already have would go to _Unpacked, then moved nothing. It now says they stay where they are.
- **2.9.4**
  - Fixed: moving something into one show's folder made that folder your library folder, so later moves and the _Unpacked folder ended up under that show. Your library folder is now kept, and put back if this had happened.
- **2.9.3**
  - Fixed: when you scanned a folder that is on the library drive (for example a show's own folder), copies already in your library were parked in an _Unpacked folder inside that show's folder. They now go to the _Unpacked folder at the drive's root, like all other leftovers.
- **2.9.2**
  - When a folder is emptied by moving extras out or bringing a folder in, its leftover pictures, .nfo and note files are first moved to _Unpacked on the drive, like other leftovers, so the folder can be deleted. Videos and documents are never touched.
- **2.9.1**
  - A show's Extras menu now lists "Move extras out..." and "Bring in another TV folder..." at the top, above the extras themselves.
  - Folders left empty after moving extras out (or bringing a folder in) are deleted by themselves. A folder that still holds any file is left, so nothing else is touched.
- **2.9.0**
  - Settings > Phone and privacy > Compare phone with library: looks through the phone's Download folders and sorts every video into already in your library, not in your library, and left alone (unfinished, empty or still downloading). You can remove the ones already in your library, either into a holding folder on the phone that you can undo or by deleting them, after ticking which. You can bring over the rest, and Auto move takes them with its usual checks. A library entry whose file is missing from the drive, or tiny, doesn't count as having the episode.
  - Auto-pick no longer checks the audio of shows made only in your language (TMDb says which), so those never get the "audio not confirmed" note.
  - For the ones that are checked: once Kodi has scanned the file, the Downloads row says whether the file really has audio in your language.
  - When an update arrives while Sortovia is open, a note says it is updating and will reopen by itself, so it doesn't look like a crash.
  - Fixed: duplicates and replaced copies were parked in an _Unpacked or _Replaced folder inside a show's folder when a move's destination was that show. They go to the drive's main folder now, as they do for every other move.
  - Moving extras into a show's Extras shows "Moving 3 of 20" with the file name and a bar that moves, so it no longer looks stuck.
  - Developer menu: Test the IMDb Trailers add-on, to see whether it can play trailers in place of YouTube.

## 2.8 – Auto-pick choices
- **2.8.1**
  - Settings > Phone and privacy > Clean up phone downloads: finds videos in the phone's Download folders that were never downloaded (all empty) or stopped part-way, shows them with sizes, and deletes the ones you tick after you confirm. Anything a torrent client is still downloading, or that was written to in the last half hour, is left alone.
  - Fixed: a move that Kodi's closing cut short (for example half a season) now starts again as soon as Kodi opens, instead of waiting half an hour and using up one of its tries.
  - Fixed: moving a folder you picked from the phone's folder list found nothing ("0 files") because the phone's address was never filled in. It is now.
  - Fixed: the torrent details page showed web-page code (such as line-break tags) in the uploader's description.
  - Downloads: auto-pick rows use the whole row. Their name and details have more room, and the one word on the right sits at the far edge.
- **2.8.0**
  - Auto-pick settings gained: an ideal size per episode (it tries the closest size first, then moves outward), a 480p fallback after 720p, a codec order (H.265, H.264, AV1, XviD in the order you like) and saved setups. High, DVD and Low quality are built in, and you can save your own.
  - Picture can now be 1080p, 720p or 480p. DVD rips with no "p" in the name count as 480p.
  - Search details now include the uploader's own description (encoder, bit rate, audio) for results from The Pirate Bay and Nyaa, plus the date added and leechers.
  - Downloads: auto-pick rows no longer run into the words beside them. A finished one says "audio language not confirmed" instead of looking stuck on "Check audio".
  - Season packs menu shows a tick beside the current choice, and its card is no longer cut off.
  - Bring in another TV folder: finds folders by the show's name even when the show's own folder has a different name (such as a year or "US"), and lets you tick several folders at once.

## 2.7 – Auto-pick
- **2.7.2**
  - Fixed: featurettes downloaded on the phone were skipped, because spaces in their names weren't read properly.
  - Fixed: featurettes numbered like episodes now go to the show's Extras instead of becoming a show of their own.
  - Titled OVAs stay with their show: in Specials when TMDb lists the title, otherwise in Extras.
  - Hold a show > Extras > Bring in another TV folder: moves a stray folder into the show after you tick what to move. Nothing is deleted.
  - Developer menu: Send the video library to my phone.
- **2.7.1**
  - On the Search page, X now means Details everywhere: on a search result, a missing episode, or a show or movie in Discover.
  - Edit search words is now a button inside the details of a missing episode or Discover row.
  - X on Auto-pick ticked opens the auto-pick settings. They're also under Settings > Search and missing episodes.
  - Discover: each row has a Trailer button, which plays in Kodi's YouTube add-on.
  - Fixed: Season packs looked like it did nothing when pressed. It now opens a menu: first episodes first, or any order.
  - Fixed: holding A did not open details, although the last version said it did. Use X.
- **2.7.0**
  - Auto-pick: on the Missing episodes page, tick episodes and press Auto-pick ticked. It chooses a release for each one (for example Example Show S02E03) and downloads it through Real-Debrid.
  - Settings > Real-Debrid > Auto-pick settings sets the audio language, whether 720p is allowed when there's no 1080p, the largest size per episode, the fewest seeders, and how long a stuck download waits.
  - It checks for your audio language (English, for example). When a release doesn't say, it reads the real audio tracks on Real-Debrid before downloading.
  - A download that is stuck or fails is replaced with the next release.
  - BiglyBT (or your other torrent client) is used only after every release has failed. A season pack goes to it whole.
  - Downloads > Real-Debrid shows each Auto-pick job's progress, with Stop auto-pick in its options.
  - Search: press X or hold A on a result for its details, with Check on Real-Debrid to see the real audio tracks.

## 2.6 – Remove from packs, TV extras
- **2.6.0** (get the new Sortovia Helper app too)
  - Fixed: made-up TV shows (Season folders listed as shows) could come back after a scan. Clean the library now waits for a running scan to finish first.
  - Downloads: hold A on a pack or an episode for its options, including Remove, which asks whether to keep or delete the files.
  - Downloads has a Remove button at the bottom for everything ticked. The Failed button moved into the Failed view.
  - Downloads: X now opens the options instead of ticking the whole pack at once. Y still ticks.
  - TV extras (behind the scenes, interviews) now go in the show's own Extras folder. Specials stay in Specials. A show's menu has Extras (Sortovia), which plays them and moves ones you already have, after showing you the list.

## 2.5 – Packs, ticking and fewer freezes
- **2.5.0** (get the new Sortovia Helper app too, or packs download backwards)
  - Downloads shows a pack as one row that opens to its folders and episodes. X ticks or unticks the whole pack, Y ticks one row, and remove, move and the other actions work on everything ticked. Tick all / Untick all are in the row menu.
  - Fixed: many buttons froze the screen until they finished (Downloads, Search, Discover, Missing episodes, sending downloads, Move finished, Real-Debrid and YouTube menus). They now work in the background with a note in the top right, or show a page with Cancel.
  - Fixed: Real-Debrid downloaded episodes you already had. It now checks your library first and remembers what it has fetched.
  - Fixed: packs downloaded out of order.
  - Fixed: made-up shows (Season folders listed as shows). Library > Tidy the library > Clean the library offers to remove the ones already there, and shows you the list first.
  - The Real-Debrid auto-download setting is now a clear On/Off checkbox.
  - Helper app: the update button now installs updates itself (from the next update on).

## 2.4 – Copy everything from your phone
- **2.4.18**
  - Fixed: made-up shows (Season folders as shows) came back on every start. Kodi looks for a show's settings under the TV folder written D:/TV/, but saves the TV folder as D:/TV\ with the settings, so scans guessed. Sortovia now gives the other spelling the same settings.
  - Library > Tidy the library > Name every show for Kodi now shows progress (show by show, with Cancel) and says how many shows already had a tvshow.nfo, how many were written, and how many have no TMDB or IMDb number yet.
  - YouTube downloads: pieces are fetched four at a time and in 10 MB requests, which is usually much faster than one long request. A failed download goes back on the queue by itself after ten minutes, up to six times (not for private or removed videos). Needs the phone helper updated.
- **2.4.17**
  - Fixed: a BiglyBT season stopping with "Disk read error: read failed: file is closed" (or "Data Missing") after one of its episodes was moved to the Xbox. Sortovia now re-checks the torrent (what Re-verify does) and starts it again by itself, at most every 5 minutes.
  - Fixed: Fix music folder names still left the old folders ("copy failed - original kept"). Kodi read the %2C in the old folder's name as a comma and looked in a folder that wasn't there. The name is now passed to Kodi the right way, so the songs move and the old folder goes.
- **2.4.16**
  - Fixed: Library > Tidy the library > Fix music folder names showed nothing while it looked through your music and renamed folders. It now shows a progress page (folders read, then which folder is being renamed) with Cancel.
  - Fixed: Fix music folder names left half the folders alone when the song was already in the right folder. The extra copy (same song, same size or smaller) is now removed, and any other problem is written to the log with its reason.
- **2.4.15**
  - Fixed: made-up shows (a Season folder showing up as a show with another name) kept coming back after every episode Auto move added. Kodi was asked to scan only the show's own folder, which has no TV setting, so it guessed. It now scans the TV folder, which finds the new episode and doesn't guess.
  - Fixed: a sort of the whole phone could move a finished episode out of a BiglyBT season that was still downloading. BiglyBT then said the file was closed and needed Re-verify. A sort now leaves files of unfinished BiglyBT torrents alone; Auto move still moves each finished episode safely (it marks it Do not download first, as before).
  - Fixed: music from the phone got folders like Artist%2C%20Name. New music now gets a real comma and space.
  - New: Library > Tidy the library > Fix music folder names. Renames existing folders with %2C%20 style codes (after you see the list), then updates Kodi's music library for them. Songs only change folder.
  - YouTube: React, Preact and other web lessons go to Tutorials > Web Development, and AI videos to Tutorials > AI. A video found with a search goes into a folder named for that search.
  - YouTube: festival sets and concerts (Lost Lands and others) go to Music Videos.
  - YouTube: there is one catch-all folder now, YouTube videos. Lessons with no known program go there too instead of Tutorials > Other.
  - Settings > YouTube > Tidy YouTube folders also moves concerts and music videos out of YouTube videos into Music Videos, and makes a folder from any word that is in 3 or more titles left in YouTube videos or Tutorials > Other.
- **2.4.14**
  - Fixed: Transfer / sort > My phone over Wi-Fi trapped you in the folder list. B at the top of the list now takes you back to "Where are the downloads?" instead of carrying on with all of Download.
  - Fixed: scanning the whole phone and SD card said "the phone's share didn't start" when an older share was still running on the phone. The helper now stops the old one first.
- **2.4.13**
  - Fixed: short shows were skipped as samples. An episode with a number (S01E03) now counts as real from 10 MB, instead of 50 MB. Clips without an episode number still need 50 MB.
  - New: Library > Tidy the library > Bring back missing episodes from _Unpacked. Finds episodes and films parked in _Unpacked that the library doesn't have, shows the list, and moves them back after you say yes. Nothing is replaced or deleted. Of several copies of one episode, the best comes back.
  - Fixed: "Add new files to the library" skipped the Movies and Music Videos folders (Kodi said the folder "does not exist"). It now scans them by the exact path Kodi stores.
  - The scan screen now says about how long is left, from how long the last scan took.
  - Fixed: Start now on a YouTube video downloads it beside the running one in the Sortovia Helper app too (Helper 0.1.17); before, only the Termux helper did.

- **2.4.12**
  - New: Start now on a YouTube video downloads it at the same time as the one already running, instead of putting that one back in the queue. This part lives in the phone helper, so it needs the helper updated on the phone.
  - Fixed: Tidy the library > Add new files to the library showed nothing while Kodi scanned. It now shows a progress page with how many episodes and films it has found, and says what was added at the end.

- **2.4.11**
  - New: Library > Tidy the library > Add new files to the library. Kodi looks through every video folder for episodes and films it doesn't have yet. Use it when files you moved to the drive don't show up. A few extra shows may appear; Clean the library removes the empty ones.

- **2.4.10**
  - Fixed: after sending torrents to Real-Debrid (from Search or Missing episodes) the page stopped answering clicks until the torrents finished. Sortovia now watches Real-Debrid in the background, so you can keep browsing.

- **2.4.9**
  - Fixed: a torrent Real-Debrid never started (stuck at 0%) waited 30 minutes before Sortovia sent it to the torrent app instead. It now gives up after 10 minutes, or 4 minutes when Real-Debrid says nobody is sharing it.

- **2.4.8**
  - New: a Real-Debrid tab along the top of Downloads. A torrent you sent to Real-Debrid that Real-Debrid is still fetching used to be on no list at all until it reached the phone. It's listed there now as "Waiting on download from Real-Debrid", and moves to the phone's list by itself when Real-Debrid has it. You can stop waiting for it, or delete it from Real-Debrid too.
  - New: a search result you already sent to Downloads says "Sent to Downloads" on the right, on later searches too, so you don't send the same file twice. (One already in your library still says "In your library".)
- **2.4.7**
  - Fixed: Download on a search result could freeze the screen. The "Sending to Real-Debrid" progress box opened behind Sortovia's screen, so nothing could be pressed and Kodi had to be closed, which also lost the download. It now uses Sortovia's own progress screen, and B cancels it.
  - Finished downloads are listed newest first, so the episode or video that just finished is at the top.
- **2.4.6**
  - New, for Xbox: Settings > General > Updates and backup > Xbox: stop the error when Kodi starts. On an Xbox, Kodi's Version Check add-on fails every time Kodi starts (Xbox apps can't start the program it uses), so Kodi shows an error. This turns it off. Kodi still updates through the Microsoft Store, and you can turn it back on from the same place.
  - Saving DVD-player copies (and parking other duplicates in _Unpacked) now shows its own progress, "Saving DVD-player copies: 12 of 50". Before, the bar stayed at 97% on the last file copied and looked stuck.
  - The plan now says DVD-player copies go to (or, with Copy, are copied to) _Unpacked/DVD quality, instead of "kept in case their audio is the right one".
- **2.4.5**
  - New: Library > Tidy the library > Two copies of the same episode or movie. Finds folders holding the same episode twice (for example Show S01E01.mkv and Show S01E01.mp4), shows the list, and keeps the best copy. A copy made for a portable DVD player goes to _Unpacked/DVD quality, arranged like the library; any other worse copy goes to _Replaced. Nothing is deleted.
  - New: Library > Tidy the library > Name every show for Kodi. Puts a tvshow.nfo with the show's TMDB (or IMDb) link in each show's folder, so Kodi never has to guess a show from its folder name. One you already have is never changed.
  - Clean the library moved to Library > Tidy the library.
  - Fixed: after removing a "show" Kodi had made from a Season folder, Sortovia scanned that show's folder again, which made the same wrong show again, so that season's episodes never stayed in the library. It no longer scans it again, and notes the folder instead.
  - Sortovia now writes in its log what Kodi has stored for a show's folder before scanning it, to find why Kodi sometimes takes Season folders for shows.
  - Fixed: choosing Copy on Transfer / sort still asked every move question (leftovers, .nfo files, subtitles, videos without your language, what to do with replaced copies). Copy now goes straight to the plan, using your last choices for the library.
  - Fixed: B on a Transfer / sort question left all the questions. It now goes back one question; B on the first one leaves. Back on the whole-phone Move note returns to Copy or move.
- **2.4.3** (needs the Termux helper restarted: in Termux, kodi-share restart)
  - New: Copy or move. Transfer / sort asks whether to move (each original is deleted once its copy is checked, as before) or copy (the originals stay where they are, for example on a USB stick). Resume and Same as last time remember which one you picked.
  - New: the whole-phone copy can move too. The phone deletes each file once the library has it (copied and checked, or already there as good or better). Run it in Move mode to clear phone copies of what's already in the library. You see the list before anything is copied or deleted, and top folders like Movies and Music are never removed.
  - New: copies made for a portable DVD player (Xvid or DivX AVI, or MPEG-4/H.264 MP4, at DVD size) that have a better copy in the library are kept in _Unpacked/DVD quality, arranged like the library (TV/Show/Season 01, Movies/...), ready to copy to a USB stick. This includes a DVD copy that a better one replaces.
  - Duplicate videos from the phone are parked in _Unpacked on the library drive, not on the phone, so they no longer use phone space.
  - Sortovia keeps its own record of finished downloads on the Kodi device, so they stay on Downloads even when the download app drops them (for example a computer's torrent app removing them after seeding). Clear finished, or "Take it off this list", removes them.
- **2.4.2** (needs the Termux helper restarted: in Termux, kodi-share restart)
  - Fixed: choosing "Move in background" still froze Sortovia's menus until the whole move finished. The copying now really runs in the background: you can keep using Sortovia (and leave it) while it copies, and the result is shown when it's done. A move you start meanwhile waits its turn.
  - Fixed: finished downloads dropped off Downloads by themselves. The phone forgot them whenever it or its helper restarted, and ones already moved to the library were hidden after a day. Every finished download now stays listed, as "In your library" once moved, until you clear it.
  - Fixed: Auto move could leave finished downloads on the phone for hours. If anything else was still downloading into the same folder (for example Download/Real-Debrid), the whole folder waited. Each download now waits only for itself.
  - Fixed: after copying from the whole phone, downloads that went to the library still said "not moved yet", because the phone keeps its copy. They now say "In your library". Run the copy once more to update ones copied before this version.
  - The library scan after a background move is now part of the move, so closing Sortovia doesn't cut it short.
- **2.4.1** (needs the Termux helper restarted: in Termux, kodi-share restart)
  - Fixed: when copying from the whole phone, "Also keep a copy in the phone's Music folder" said 0 copied. It looked for the songs only in Download. It now finds them on the phone's storage and the SD card, and a song that's already in the phone's Music folder isn't copied a second time.
- **2.4.0** (needs the Termux helper restarted: in Termux, kodi-share restart)
  - New: copy everything the library is missing from your whole phone, both its own storage and the SD card, in one go. Find it under Transfer / sort > "Where are the downloads?" > My whole phone + SD card, or at the bottom of the list when you move finished downloads.
  - The phone looks through itself in one quick scan (videos, music and their subtitles; app data, camera photos and phone sounds are left out). Sortovia then shows what is missing from the library and what would replace a lower-quality copy before anything is copied.
  - Files are copied, not moved: the phone keeps all of its files. Each copy's size is checked. A better copy replaces the library's worse one by the usual rule (the old one goes to _Replaced), and anything the library already has as good or better is skipped.

## 2.3 – Real-Debrid without the VPN
- **2.3.23** (needs Sortovia Helper app 0.1.16 or newer: the app offers it under Update)
  - YouTube downloads can be moved in the queue, like torrents: Start now (ahead of the queue), Move to the top, Move up one, Move down one and Move to the bottom. Start now pauses the video that's downloading and carries on with it right after.
  - Fixed: removing a YouTube video that hadn't finished kept its half-downloaded part on the phone, using space for nothing. Its menu now says "Remove it (and the part downloaded)" and does that. Try again still carries on from the part.
  - New: Downloads > Failed... > Half-finished YouTube downloads lists parts left behind by videos removed earlier, with their size. Pick one to download the rest (or find it on YouTube by its name, at the same quality, so it carries on), delete it, or delete them all.
  - Each YouTube download you start is written to the Kodi log with its title and link, so a video can be found again later.
- **2.3.22**
  - Fixed: a whole season could download to the phone twice. A slow send to Real-Debrid wrote back an old copy of the waiting list, so a season already sent came back on it and was sent again the next time Kodi started. Now a sent torrent is never sent again, and the Sortovia Helper app (and the Termux helper) won't download a file that is already in Download or on its list.
  - Fixed: the auto move didn't move that season, because the second copy was still downloading into its folder. When the auto move waits for a folder, Downloads now says so (for example "Prairie Kings waits for 8 still downloading").
  - Fixed: pressing Waiting (or any filter) on Downloads sometimes did nothing. It jumped back to All whenever its count was 0 for a moment. The filter you pick now stays picked, and an empty one says "Nothing waiting right now."
  - Fixed: after Sortovia updated itself while open, the screen kept running the old version and could stop responding. It now reopens on the same page with the new version.
  - Every button now answers a press: Download the ticked with nothing ticked, and Next 100 with no more results, say why instead of doing nothing. A new check presses every button on every page before each release.
- **2.3.21**
  - The version history uses made-up example names instead of real show and download names.
- **2.3.20**
  - Easier first start for someone new: the welcome screen explains the controller and what comes next, saying yes to a phone shows a QR code and the address for the free Sortovia Helper app plus how to connect it, and the last step says how to do your first sort. The QR code is also in Settings > Help > Get the phone app. The guide has step-by-step Xbox install and Helper app install steps.
- **2.3.19**
  - The Xbox doesn't let add-ons change file dates, so Set file dates to upload dates is now Put upload dates in names: each YouTube video (with its .nfo and picture) becomes 2024-12-22 - Title.mp4, so Sort by: Name in Files goes in upload order. Watched ticks come along. New YouTube downloads get the date in front when they're sorted.
- **2.3.18**
  - Watched marks follow your YouTube and Tutorials videos. Kodi keeps a video's tick under the exact folder it was played from, so videos moved by Tidy YouTube folders lost theirs, and Kodi sometimes writes one folder two ways. New: Settings > YouTube > Bring back watched marks puts the ticks and resume points back, and Tidy YouTube folders now moves them with the files.
- **2.3.17**
  - Look up channel and upload date shows its progress in the corner straight away, and only looks up videos that don't have details yet. Videos YouTube has no match for aren't searched again for 30 days, so later runs are quick.
- **2.3.16**
  - Fixed: Settings > YouTube > Look up channel and upload date did nothing (it failed straight away). It works again, and then Set file dates to upload dates has dates to use.
- **2.3.15**
  - Download from YouTube no longer says it can't reach the phone when the Sortovia Helper app was only starting up: it asks the app again first.
- **2.3.14**
  - Holding down a YouTube or Tutorials video now shows Details (Sortovia), renamed from YouTube video (Sortovia).
  - New: Settings > YouTube > Set file dates to upload dates. Each video's file date becomes the day it went up on YouTube, so Sort by: Date in Files puts them in upload order. It uses the upload date from Look up channel and upload date. If the device doesn't allow changing dates on the drive, it says so.
- **2.3.13**
  - Tidy YouTube folders shows a progress window while it looks through your folders (how many it has read and which one it's in), and Cancel stops it.
- **2.3.12**
  - Crypto and trading videos (crypto, Bitcoin, Coinbase, TradingView, trading bots, day trading) get their own folder: Tutorials/Crypto Trading, even when the title also names Claude, ChatGPT or Python.
  - Settings > YouTube > Tidy YouTube folders now checks the loose videos in every Tutorials folder, so the crypto videos already sorted into Claude, Python or Other move to Crypto Trading. It shows the list and asks first.
  - A cookies file that isn't signed in to YouTube no longer replaces cookies that are. The phone refuses it, takes it out of Download, and the Xbox says so. Before, a private-tab export saved before signing in could break YouTube downloads.
- **2.3.11**
  - Episodes named like "Show Name (2026) Season 1 Episode 1" go to TV. Episode 1 had been sorted as a movie.
  - AI music videos (Suno, Udio, Sonauto, AI music generators) get their own folder: Tutorials/AI Music.
  - Videos about Claude's models (Fable, Opus, Sonnet, Haiku) go to the Claude folder instead of Other.
  - "Learn Ableton Live from Scratch" goes to Making music. "Scratch" there isn't DJ scratching.
  - Settings > YouTube > Tidy YouTube folders also moves lessons that older versions left in Tutorials/Other or in the wrong Music and DJing folder. It shows the list and asks before moving anything.
  - Newest and Largest now sort YouTube results in search. Largest puts the longest videos first, after torrents.
- **2.3.10**
  - YouTube downloads can run in the Sortovia Helper app (0.1.11 or newer), with no Termux needed. Sortovia uses the app when it says it can, and the Termux helper while the app's YouTube part is starting or when the app isn't running.
- **2.3.9**
  - Movies in Kodi is now just your Movies folder, not the whole drive, so Kodi stops trying to file TV, Music Videos and Tutorials as movies. Restart Kodi once after the update to see the change under Videos > Files.
  - Kodi had saved many TV and movie folders twice, under two spellings, with leftover entries that weren't linked to any movie or episode. Sortovia merges each folder into one spelling and removes the leftovers, once, after a library backup. Watched marks and resume points on the leftover copies are kept, so some episodes you watched from Videos > Files now show as watched. No files on the drive are touched.
- **2.3.8**
  - Fake shows made from Season folders ("Club Friday Season 12", a cartoon inside a sitcom's folder and others) stop coming back. Sortovia asked Kodi to scan the whole TV folder, which Kodi can't open under the name it has for it, so Kodi scanned every folder it knew inside it on its own, and each Season folder became a "show". A new show is now scanned as its own folder, and sorting never starts a whole video library update. After the fakes are removed, only the shows they came from are scanned again.
- **2.3.7**
  - When Real-Debrid won't take a torrent, the log now says why (it only said "RDError").
- **2.3.6**
  - A torrent Real-Debrid couldn't get is no longer lost when your torrent app (BiglyBT) isn't answering. It's kept under Downloads > Real-Debrid lists > Couldn't get, so you can send it again once BiglyBT is open.
  - Leftover folders from Kodi's library export are deleted from the drive's _Sortovia temp folder when Sortovia starts. Kodi couldn't remove the one from Nov 19 by itself.
- **2.3.5**
  - The weekly full library backup no longer brings up Kodi's "Exporting" window. Kodi's export took over the screen and could take more than ten minutes, so the backup gave up. The full backup now saves a list of every movie, show and episode, with watched marks and resume points, together with the library database, in the background in seconds. Kodi's own export is still in the backup menu for when you want a backup that Kodi's Import can restore.
- **2.3.4**
  - Searching for an 11-letter word such as "mandalorian" searches again. Sortovia took it for a YouTube video's code and looked it up on YouTube, even with only Torrents picked.
- **2.3.3**
  - New movies show up in the library again. Kodi's movie source is the whole drive, so Sortovia couldn't match the movie's folder and asked for a full library update that never reached it. It now scans the movie's own folder. On the first start, movies already on the drive but missing from the library (The Odyssey, A Story of Derry) are scanned once.
  - The Downloads number in the side bar stays after changing pages. The Downloads button was redrawn on top of it.
  - Season packs really download in order on BiglyBT. BiglyBT uses a different name for this setting, so it was ignored before. Each BiglyBT download's menu can turn it on or off, and Show details says whether it's on.
  - Move to the top of the queue on a paused torrent also resumes it ("Resume, at the top of the queue"). Torrents waiting for sources can be moved to the top or bottom too.
  - With Sortovia Helper 0.1.10, music in a .rar is unpacked by the app as well, so Termux isn't needed for it.
- **2.3.2**
  - With Sortovia Helper 0.1.9 on the phone, the app also does the phone's file jobs: moving finished downloads, deleting ones you remove, unpacking music .zip files, and keeping copies in the phone's Music folder. Music in a .rar still goes to Termux for now.
  - Sending a torrent to Real-Debrid shows a "Sending..." window with Cancel, and gives up on one after 45 seconds (it then goes to BiglyBT). Before, a Real-Debrid that didn't answer froze the screen for minutes: the cursor moved, but nothing could be picked.
  - The Downloads number in the side bar no longer disappears when the phone misses one check.
- **2.3.1**
  - Real-Debrid downloads can now go through the new Sortovia Helper phone app instead of Termux. When the app is running, new downloads go to it, and the Downloads list shows the app's downloads and Termux's together. YouTube stays in Termux for now. Without the app, nothing changes.
  - Downloads > Limits > How many download at once is now one total for Real-Debrid and torrents together. Real-Debrid gets 1 or 2 of them (its speed is shared between its files, so more doesn't help), and BiglyBT gets the rest. With 6, that's 2 Real-Debrid and 4 torrents. Before, each got 6, so 10 or more ran at once.
- **2.3.0**
  - New switch: Settings > General settings > Phone and privacy > Phone downloader: Real-Debrid only (on). The phone's own downloader then takes Real-Debrid and direct downloads only, and doesn't look for other people's computers, so Termux can stay out of your VPN for full Real-Debrid speed. Torrents go to BiglyBT, which stays in the VPN.
  - What's new shows the first time you open a new version (it waited for the second time, or didn't show), and the update check no longer offers the version you already have.

## 2.2 – Discover and tidy YouTube folders
- **2.2.9**
  - Downloads: the buttons under the list (Pause all, Clear finished...) now show their box, and the cursor shows on them. The cursor did reach them, but their pictures were missing for the sizes your labels made, so it looked like the cursor vanished. They are all one size now, and anywhere else a size has no picture of its own, the nearest one is used.
  - "Real-Debrid lists" is now just "Real-Debrid", so it fits.
- **2.2.8**
  - The log notes where each press moves the cursor, to track down the Downloads buttons problem.
- **2.2.7**
  - Downloads: Down from the last download and Right from any download now always reach the buttons under the list (Pause all, Clear finished and the rest). Before, the screen was often being redrawn while you pressed, and the press was lost.
  - Downloads redraws without rebuilding the whole screen when a download starts or a number changes, so the cursor is never lost.
- **2.2.6**
  - A finished BiglyBT download saved under a different name than BiglyBT shows is found and moved.
  - A finished download that can't be moved waits 10 minutes before the next try, instead of trying every 2 seconds.
- **2.2.5**
  - Updates install by themselves while Sortovia is open, and the new version opens next time. Settings > General > Updates and backup > "Install updates by themselves" turns it off.
- **2.2.4**
  - Moving around goes 1 place per press again. In 2.2.3 a press could move the cursor 2 places.
  - The cursor is easy to see: a button it's on is a clearly lighter colour, and a chosen one (like Movies) gets a white edge.
  - Season packs download in episode order, so the first episodes are ready first. This works with BiglyBT, qBittorrent and Transmission, and it's on by default. Settings > General settings > Search and missing episodes switches it off. The phone's own downloader (aria2) can't download in order.
  - Discover: ticking TV or Movies while the list is still loading now loads the new list (the change was dropped).
  - The Downloads number in the side bar counts downloads waiting their turn too, and updates by itself on every page within a few seconds.
- **2.2.3**
  - A download that came down damaged (a .rar that's only zeros, like one Zeds Dead album) is now spotted the first time. It shows as Failed in Downloads and Auto move stops trying it. Before, it was copied to the Xbox and tried again every run and every time Kodi started.
  - Auto move's progress stays in the small bar in the corner, and nothing shows while a video plays. Before, a full-screen "Looking inside packed albums" or "Listing files" screen could pop up over a show.
  - Downloads: Down from the end of the list, and Right from a row, reach the buttons under the list again. The list's refresh every second no longer puts the cursor back where it was a moment before.
  - Search: after you pick a missing episode, the Missing episodes tab goes straight back to the list.
  - YouTube videos in Finished show their own title, not their folder ("YouTube videos", "Other"). Details shows the video's channel, upload date, length and link.
  - B gets you out of Sortovia without going round pages you already visited.
- **2.2.2**
  - The "update is ready" banner on Home shows each step while it updates (downloading, then the new files going in). It used to sit for up to half a minute with nothing on screen.
  - While a progress screen or a menu is open, the page under it can't take the cursor any more. Before, the cursor could wander onto the hidden page, where pressing A did nothing (Downloads in the side bar "not opening").
  - Picking a page in the side bar keeps the cursor where it belongs (Downloads lit up Library).
  - The Downloads number in the side bar keeps up on every page (it stayed at 3 after several downloads were picked on Search).
  - Sending to Real-Debrid says how many were sent.
  - Search hides torrents with 0 seeds and says how many it hid. Settings > General settings > Search and missing episodes switches this off.
  - Missing episodes: episodes that are downloading get a green DOWNLOADING label. Shows you have every aired episode of aren't looked up again until their next episode airs (or once a week when no date is known yet). Where to watch is off unless you switch it on under Settings > General settings > Search and missing episodes; when it's on, it runs after the check.
  - Searching several episodes: "Searching for..." shows at the top, not on top of the results already listed.
  - The Top row / Bottom row hints show a D-pad with the side to press lit up, marked L or R.
- **2.2.1**
  - Missing episodes: an episode that's downloading says "Downloading" on its row, also when the show's name has an apostrophe ("Sam's Sandwiches" downloads as "Sams.Sandwiches"); whole missing seasons count a season pack.
  - Search the ticked: every episode's results stay on one list, grouped, each saying which episode it's for (the list was replaced by each search).
  - Torrent searches leave out a leading "It's" and apostrophes ("Greys Anatomy"), as file names write them. Put the words in "quotes" to search exactly.
  - Missing episodes skips shows that have ended and that you have every episode of. It asks the first time; Settings > Library changes it.
- **2.2.0**
  - Search > Discover: popular, top rated and new shows and movies from TMDb, by genre (the TV and Movies boxes say which). Each row shows the year, rating, genres and a line of the story, and says when it's already in your library. A searches for it, X changes the words first, Y ticks several to search at once, Show more lists more, and Back returns to the list. It uses the free TMDb key from Where to watch (it asks once if there isn't one).
  - Settings > YouTube > Tidy YouTube folders: lessons in YouTube videos move into Tutorials, the old Music and DJing folder moves into Tutorials, and folders with nearly the same name are merged. It shows the list first and asks; nothing is deleted.
  - Search: the Tick and Back hints no longer cover Paste a link; shorter sort names leave room for Discover.

## 2.1 – One window, same menus everywhere
- **2.1.2**
  - Show details is first on every download's menu: where it came from, size, state, when it was added and finished, where the files are, whether it's in your library, and for a season pack every file and whether it's done or already in your library.
  - Missing episodes lists whole missing seasons too, and sorts single episodes first and whole seasons last; the other sorts are A-Z, Newest and Oldest.
  - Fake shows (a show's Season folders looked up as shows of their own, e.g. "Club Friday Season 12") stop coming back: Sortovia clears the setting in Kodi's library that made Kodi treat those show folders as TV folders.
  - The Downloads header no longer writes the phone message over the clock and the auto-move line.
- **2.1.1**
  - Missing episodes scrolls: Down moves through the whole list (it went back to the top every time), from a row's Search button too.
  - The hints at the bottom of Missing episodes no longer cover the Scan again button.
  - One Sortovia icon again (2.1.0 showed two).
  - Opening is quicker: the library check and the picture folder check run in the background.
  - Downloads opens quicker: the phone, BiglyBT and YouTube are asked at the same time.
  - Pick several downloads (X away from the rows) works, for every kind of download, with the same menu as ticked rows.
  - When an action for several downloads partly fails, one message says what worked and why the rest didn't.
  - Updating shows its progress on Sortovia's screen.
- **2.1.0**
  - Sortovia is one window now: menus and messages open on top of the page, and when a video starts Sortovia closes without knocking the video out of full screen.
  - If a page hits an error, you get a message and Home instead of Sortovia closing.
  - Every download has the same menu on A and on X, whichever source it's from: phone, BiglyBT, YouTube, Xbox or library. Queued YouTube downloads can be paused, and torrents with no peers can be paused too.
  - Torrent controls work the same for the phone and BiglyBT: pause, resume, start now, move up or down the queue, check the files again, look for more sources, pick files, speed limits and Show details (files, peers, trackers, ratio).
  - "N of M done" messages count what really worked. If the phone can't be found you get one clear message.
  - Y ticks search results. A on a row you haven't ticked opens that row's menu.
  - Missing episodes: A searches straight away, X lets you change the search words, Y ticks episodes so you can search for several at once, and Back returns to the list. The list can be sorted and can leave out ones already downloading.
  - Torrents sent from Search can go to the same place every time: say yes to "Every time?" once. Reset it in Settings > Torrent clients.
  - Damaged archives show as failed instead of being tried again and again.
  - BiglyBT downloads with odd file names move into your library properly.
  - Finished downloads whose files are gone no longer show.
  - Downloads opens faster, Clear finished is quicker, and text size changes right away.

## 2.0 – A new look
- **2.0.11**
  - Every question, message and list now uses Sortovia's new look: OK and yes/no boxes, lists to pick one or tick several, progress boxes with a Cancel button, and the reader for the guide, reports and long messages (Up and Down page through it). Only Kodi's keyboard and file browser stay Kodi's.
  - Sortovia opens straight to its window. The update check runs in the background, and a new version shows as a banner at the top of Home. Select it to update.
  - The welcome screen is a new page with the logo, the example folders and one Get started button.
  - The music genre picker is a new grid: chips coloured by where the genre came from, ticks kept when you change pages, and Previous, Next, Change one track, Skip and Save buttons.
  - The Real-Debrid sign-in QR code and the problem-report QR code use the new look.
  - The old downloads list window is gone. Its two extra checks (Real-Debrid files that arrived short, and saved magnet links) now happen on the Downloads page.
- **2.0.10**
  - The side bar no longer shows D:\'s free space. The Xbox never lets an add-on read it, so it was always empty.
  - The time shows at the top of Downloads (left of Auto move) and at the bottom of the side bar on every page.
  - Missing episodes scrolls with Down on the last row's Search button too (it was stuck there).
  - Missing episodes can leave out episodes that are already downloading or in the queue (the Missing episodes button > Leave out ones downloading).
  - Finished downloads that were already moved to your library now say "In your library" instead of "Not moved yet".
  - The public trackers added to every torrent were updated to 19 that answer, and BiglyBT torrents get the new list too.
- **2.0.9**
  - When the phone stops answering, Downloads says so and tells you what to type in Termux (kodi-share restart), instead of showing an empty list.
  - Two public trackers that no longer answer were removed from the ones added to every torrent.
- **2.0.8**
  - Moving around is easier: Left and Right go to the nearest thing on that side. The left stick jumps to the top row and the right stick to the bottom row, with hints for both next to B Back.
  - The Downloads list no longer flashes or empties when the phone is slow to answer. The last list stays up for a few minutes.
  - Downloads shows when Auto move last moved something and when it looks next.
  - Y ticks downloads on the Downloads page. A on a ticked one moves, removes or deletes all the ticked ones together.
  - "Move everything" counts folders and files on the phone (a season counts once). It shows one message at the end, not one per folder.
  - Moving a YouTube video whose name has # or unusual symbols works.
  - The YOUTUBE, REAL-DEBRID and other tags keep their own colour and fit their text.
  - The side bar shows the real Sortovia logo.
  - Extras in a folder called "Videos" no longer turn into America's Funniest Home Videos. The wrong show is removed and its files are moved to _Unpacked\TV extras.
  - The Real-Debrid watcher restarts after an update (the old version kept running until Kodi restarted).
- **2.0.7**
  - Sortovia opens straight to its window. The empty old-style list no longer shows while it starts.
  - Picking a download on Home opens the same menu as on Downloads.
  - "Carry on" is now called "Resume" everywhere.
  - Downloads has an "At once" button that sets how many download on the phone at the same time.
  - "Move to D:\" is one list: everything finished, only Real-Debrid, Torrents or YouTube, or pick which ones. YouTube downloads are included, and the extra "Sort which?" step is gone.
  - Search has a "Missing episodes" button. It scans your TV library, then lists each missing episode in its own search box with a Search button.
  - Tries more ways to read the free space on D:\ and writes what worked to the log.
- **2.0.1**
  - The cursor stays where you put it. It used to jump back to the top every few seconds while a page refreshed.
  - On Downloads, Right from any download goes to the buttons along the bottom (Move finished and the rest).
  - Moving finished downloads finds the phone again. "Move finished", "Move just this" and unpacking music on the phone were looking at the wrong address and found nothing.
- **2.0.0**
  - A new window: a side bar that's always there (Home, Search, Downloads, Transfer / sort, Music, Library, Settings) and one page beside it. Left reaches the side bar, Right goes back to the page. Y opens Search and X opens Downloads from anywhere. A mouse and keyboard work on everything.
  - Home shows what's going on: the search box, what's downloading with its progress, what just arrived in your library, and the switch that moves finished downloads by themselves.
  - One Search for torrents and YouTube: tick TV, Movies, Music, Tutorials or Comics, pick Torrents, YouTube or Both, and re-sort the results with one press (best match, seeders, newest, largest, views, name). Every result says where it's from, and "In your library" when you have it. Paste a link takes a YouTube video or playlist, a magnet, a file-host link or a web page of links.
  - One Downloads list for the phone's torrents, BiglyBT, Real-Debrid and YouTube, with All, Downloading, Waiting, Finished and Failed. A pauses or carries on (or retries a failed one), X has everything else for that download. Your Real-Debrid torrents, feeds and recent downloads are under Real-Debrid lists.
  - Music, Library and Settings are pages of cards, eight at most, so nothing scrolls. Backups and the drive letter fix are under Library > Maintenance, with Restore the video library.
  - Settings > Look makes the text bigger.
  - The old home (tiles or a list) and the separate YouTube and Real-Debrid menus are gone; everything they had is in the new pages.

## 1.68 – Edit tags, and quiet while you watch
- **1.68.6**
  - Find missing episodes also saves its list as Download/missing-episodes.txt on the phone, replaced each time, so you don't have to dig through the logs folder for it.
- **1.68.5**
  - Duplicate songs are deleted when the copy already in your library is the same size or bigger. Duplicate videos are never deleted: they're moved to _Unpacked, in case their audio is the right one.
  - Cover pictures left in a music download's folder go into the album in your library as cover.jpg, which Kodi shows as the album's art. If the album has its art already, the picture goes to _Unpacked instead.
  - Music download folders that only have leftovers (pictures, .nfo, .txt) are tidied into _Unpacked, and the folders left empty are removed. Before, only TV and movie folders were tidied.
  - Album folders on the phone are matched to your library again (their names came over the share with %20 in place of spaces, so nothing matched).
- **1.68.4**
  - Release leftovers on the phone (.txt files, empty placeholder videos BiglyBT leaves behind) are tidied again: the phone moves them into _Unpacked itself (Kodi can't make folders there), and empty placeholders are deleted. The error no longer says "drive full?" when the real problem was a folder that couldn't be made.
- **1.68.3**
  - Anime named like "[Group]_Show_Ep15_(...)" or "Show Episode 15" is sorted as an episode (it was skipped as "can't tell TV vs movie").
  - A finished BiglyBT torrent whose files were already moved out is taken off BiglyBT's list, instead of being tried every two minutes.
- **1.68.2**
  - The spinning wheel that kept coming back: Sortovia was scanning the whole TV folder under a spelling Kodi has no TV setting for, so Kodi made "shows" out of Season folders, Sortovia took them out and scanned again, over and over. Scans now use the TV folder exactly as Kodi has it, and that clean-up scan runs at most once every 12 hours.
  - Finished BiglyBT torrents whose folder name differs from the torrent's ([Exiled-Destiny] Paragon) move to Download/Torrents again.
  - Downloads: "Delete it" on a download removes it and its part files from the phone (BiglyBT downloads, and finished phone downloads). It asks first.
- **1.68.1**
  - Downloads: a waiting download can go to the top of the phone's queue (next to start) or the bottom; Pick several does it for many at once.
- **1.68.0**
  - Tag Studio > Edit tags: pick a song, or several (an album), and change any tag by typing: title, artists, album artist, genre, key, tempo, year, track, composer, label and more. MP3, FLAC and M4A. Undo the last tag edit puts the old tags back.
  - While you watch a video, Auto move works out of sight: no corner bars or notes, and library scans wait until the video ends. Kodi's own "Scanning for new content" bar is turned off for these scans. Background work no longer refreshes the screen behind it (that showed the spinning wheel over and over).
  - Finished BiglyBT torrents with several files (a season, Paragon) now leave BiglyBT's folder and reach your drive: BiglyBT names the torrent's own folder as its download folder, so Sortovia was looking one folder too deep. "Move to D:\\" finds them again.
  - Downloads: a finished BiglyBT download has "Move it to D:\\ now". The top row has "At once: N" to choose how many download together on the phone (1 to 16).
  - YouTube search: Cancel works while it searches.
  - Real-Debrid fetching list opens much faster (all asked at once) and tries a failed look again.
  - The highlighted row's edge is a thin line again; it had been stretched over the start of the text.
  - Check for updates now is under Settings and Help, next to Settings.

## 1.67 – A new Home: what you use most is one click away
- **1.67.9**
  - Fixed: a show kept leaving the library, while made-up shows (Club Friday, America's Funniest Home Videos...) appeared holding its episodes. Auto move asked Kodi to scan the show's folder under a spelling Kodi didn't know, so Kodi turned each Season folder into a "show"; the clean-up then took the real show out for holding them. Scans now use Kodi's own spelling, a new show is filed by scanning the TV folder, a "show" made from a Season folder is always removed (even one with episodes), and the real show is never removed for holding them. After a clean-up the TV folder is scanned once, so the real shows come back.
- **1.67.8**
  - BiglyBT: every unfinished torrent gets the same 12 extra public trackers the phone's own downloader uses (more trackers, more peers), once each, by itself.
- **1.67.7**
  - Tag Studio, Tools, and Settings and Help on Home open their menus right away (Tag Studio did nothing before).
  - Downloads: each one's status sits in its own column on the right.
  - Downloads: "Resume" for paused ones and "Retry" for failed ones, instead of "Carry on" and "Try again".
  - Downloads > Pick several: move the finished ones you ticked to your drive, or resume, retry or pause just those.
  - Finished BiglyBT torrents whose names have characters the share can't move (like @) are moved by the phone itself, so they reach your drive.
  - Every torrent's magnet link is saved (BiglyBT ones are made from their hash), so a stuck torrent can always be fetched again.
  - Music packed in a .rar or .zip is unpacked on the phone before it's sorted, so the songs come out whole and land in the right album folder. For .rar, type pkg install unrar in Termux once.
  - Phone space: finished downloads move into Download one file at a time and only when there's room; a move a full phone stopped carries on later instead of leaving a half copy behind. Removing an unfinished download deletes its part too, and the same Real-Debrid file is never queued twice.
- **1.67.6**
  - Downloads: full file names, with a short status after each (Downloading 42%, Queued, Failed, Downloaded, Waiting for peers). The highlighted row is dark with a bright edge, so its text can be read.
  - Downloads: from the list, Right jumps to the buttons along the bottom and Left to the filters, without scrolling the whole list.
  - Drive names read "D:\\": "Move to D:\\", and "Auto move to D:\\ (Xbox): on".
  - After Auto move, Kodi scans only the shows, movies and albums that got something new, not the whole library (which also went through every movie).
  - Selecting "Real-Debrid fetching ..." on Home no longer stops anything. It lists everything Real-Debrid is fetching and what's downloading from it; pick one for its progress, seeders, speed, time left and when it was added.
  - My Real-Debrid torrents: choose what to show (everything, not downloaded yet, not in the library yet, only 100% ready, only not ready), and each row says where it is (in your library, on the phone, not downloaded).
- **1.67.5**
  - Kodi no longer scans the whole library after every single episode Auto move brings over. That kept Kodi scanning (and showing its busy wheel) nearly all the time. Auto move now updates the library once, when downloads have gone quiet for a couple of minutes, and never while a scan is already running. Sorts you start yourself still update the library straight away.
- **1.67.4**
  - No more "Couldn't save progress - Resume won't be offered" pop-up every time Auto move sorts something. Auto move never offers Resume (it simply tries again later), so there was nothing wrong.
  - Fixed a crash when taking torrents from the queue (Downloads > Torrents).
- **1.67.3**
  - Episodes named with a show's short name, like "SS S14E07", go into the show's own folder (Sam's Sandwiches Shop), not a new "SS" folder. The full name comes from the download's folder, or from a show in your library whose words start with those letters.
  - Episodes that already went to a short-name folder (TV/SS) are moved into the show's folder once, by Auto move.
- **1.67.2**
  - Unfinished downloads are no longer copied to the Xbox. BiglyBT makes each file at its full size before downloading it, so a half-done episode looked finished. Sortovia now looks inside every video before copying it; one with empty parts stays on the phone until it's done.
  - An episode that finishes in a season still downloading is marked "Do not download" first and moved a couple of minutes later, after BiglyBT has written all of it.
  - A copy that comes out empty (0 bytes) no longer counts as done, and the original is kept. Empty episodes left on the Xbox by earlier failed copies are replaced the next time that episode is sorted.
  - Auto move tries again what it left behind (album covers, episodes that failed to copy): up to three times, half an hour apart. Everything left on the phone so far gets a fresh try.
- **1.67.1**
  - Auto move works again after an update. The watcher kept running the old version until Kodi was closed, so the fixes in 1.66.0 never ran. It now restarts itself within ten minutes of an update.
  - Courses go to **Tutorials** as a whole: Lynda, Udemy and folders like "Electronic Music Production in Ableton Live (Level I)" land in Tutorials/<program>/<course>/ with their lessons, exercise files, loops and project files, keeping their own sub-folders. Short lesson videos are no longer skipped as "too small".
  - A packed course with music in it (exercise loops) is no longer unpacked as an album. The course left in the work folder by that mistake is sorted to Tutorials once.
  - Downloads Auto move had already tried once are looked at again with the new rules.
- **1.67.0**
  - Home is six big tiles: **YouTube**, **Torrents** and **Downloads** (the search or the screen opens straight away), **Tag Studio**, **Tools**, and **Settings and Help**. They work with a controller (D-pad, A, B), a mouse (point and click) and a keyboard (arrows, Enter, Backspace). What's running (a move, a Real-Debrid download, Auto move) shows in a strip above the tiles; select it to open it. Back leaves Sortovia.
  - Tag Studio holds the music tools that were spread over File and Library: Find genres, Fix music tags, Undo, Get tags from the phone, Check music art, and Save the sound of a video (you can now pick the video from here too).
  - Tools holds Sort a folder, Library, Files, Backups and DJ and playlists. "Drive letter changed? Fix the library" is here on an Xbox only. Settings and Help holds Settings, Real-Debrid, the YouTube choices and Help.
  - Prefer Kodi's plain list? Settings and Help > Home: a list. If the tiles can't open, the same six entries show as a list.

## 1.66 – Save the sound of a video, and YouTube downloads move by themselves
- **1.66.1**
  - Torrent search results can be sorted: most seeders, most leechers, newest or oldest, name, biggest or smallest (the order you pick is kept for next time). Each result shows its leechers and the date it was added, where the index says.
  - More than 100 results: the list shows 100 at a time with Next and Previous, and "Search further" at the end asks the indexes for their next page. Pick a result to tick it (or untick it). Ticks stay as you change page or order, and "Send N ticked to Real-Debrid" is at the top.
- **1.66.0**
  - Hold down a video (MP4, MKV, WebM, M4V, MOV) and choose "Save the sound (Sortovia)". The sound is copied out exactly as it is, so nothing is lost and the file is no bigger than the sound already in the video: AAC becomes an .m4a, MP3 an .mp3 and FLAC a .flac. Before saving you can fill in the artist, title, album artist, album and genre (guessed from the video's name), and choose the folder. Sound that would have to be converted (Opus, which most WebM videos use, or AC-3 and DTS) needs the Sortovia phone app, and Sortovia says so.
  - Auto move now also moves finished YouTube downloads from the phone, to the same place YouTube's Sort uses. Videos that don't look like lessons or music stay on the phone until you sort them by hand.
  - Auto move waits until a download has really finished: nothing empty, nothing still growing, and nothing BiglyBT is still downloading. Before, a torrent BiglyBT was downloading straight into Download/Torrents could be moved as a pile of empty files. A folder is moved once everything new in it is finished. Something that stays empty for half an hour is left on the phone.
  - A season BiglyBT is still downloading: each episode that has finished is marked "Do not download" in BiglyBT and moved to the Xbox straight away, while the rest carries on. When the season finishes, what's left of those episodes isn't moved twice.
  - A TV show with no episodes in your library (Kodi matched a folder's name to a show, but nothing in it was an episode) is now taken out by itself when Kodi starts, like the other shows that aren't real. The log names the folder it came from.

## 1.65 – A downloads screen with buttons, and moving one download at a time
- **1.65.5**
  - Downloads: a finished download now has DOWNLOADED in front of its name, and says whether it has been moved to your library yet. A download that is running always shows its percentage.
  - "Failed - tried 3x" says when it was last tried and how many times it has been put aside (it counts from now on; older ones show once). This needs the phone's helper updated: in Termux, kodi-share stop, then kodi-share.
  - "Move to the Xbox" is now "Move to G:/" (your library's folder), and Auto move names the folder the same way. "Real-Debrid takes what it has" is now "Get stuck torrents from Real-Debrid": it asks Real-Debrid which waiting torrents it already has, and downloads those from Real-Debrid instead.
- **1.65.4**
  - Fixed: Downloads showed its buttons as rows in one long list. Kodi refused to build the screen, so the plain list was shown instead. Now the filters sit above the list and the buttons along the top and bottom, as intended.
  - Downloads has separate Pause all and Resume all buttons, and Pick several: tick any downloads, then carry them on (a failed one is tried again), pause them or remove them.
  - YouTube's Downloads is the same kind of screen, with the same buttons.
- **1.65.3**
  - Fixed: Kodi closed while unpacking a .rar. The archive was saved on the Xbox under a garbled name ("%20" for spaces), so Kodi couldn't open it, and then Kodi crashed on a second, older way of opening it. The name is right now, and the older way isn't tried any more.
  - If Kodi ever closes while opening an archive, that archive is skipped from then on and left on the phone to unpack there, so one bad file can't keep crashing Kodi.
- **1.65.2**
  - Each step with an archive (copying it to the Xbox, opening it) is written to the log first, so if Kodi closes while unpacking, the log shows which archive and which step.
- **1.65.1**
  - Copying an archive from the phone shows its progress in a corner (MB copied of the total), so a slow copy no longer looks like Kodi froze. It copies in chunks, which can't hang at the end of a file the way Kodi's own copy can on the Xbox.
  - The phone never fills up with downloads: below 5 GB free, the phone pauses its torrent and Real-Debrid downloads and holds new YouTube ones, and carries on once there's 7 GB free. Downloads says so at the top. Needs the phone helper updated: in Termux, kodi-share stop, then kodi-share.
- **1.65.0**
  - Fixed: Kodi closed while unpacking a .rar from the phone. Kodi's archive reader can't read one straight off the phone, so each archive is now copied to the Xbox first and unpacked there.
  - Packed albums are unpacked one at a time on the Xbox, not all at once on the phone, so the phone no longer runs out of space. Once every file is out and checked, the archive is deleted from the phone; the songs leave the phone when they're in your library.
  - Downloads is a new screen. The filter buttons (All, Waiting, Downloading, Queued, Done ...) sit right above the list, downloading ones are at the top of the list, and Pause, Move to the Xbox, Clear finished and Refresh are buttons along the bottom.
  - Move just one finished download: select it in Downloads and pick "Move just this to the Xbox". Or use Move to the Xbox > Pick which ones and tick several.
  - My Real-Debrid torrents shows where each one is: downloading or queued on the phone or the Xbox, on the phone and not moved yet, or in your library.
  - YouTube search has "Show more results" at the end of the list, and videos you've already downloaded say so. Torrent search results you've already downloaded say so too.
  - "Show more results" needs the phone helper updated: in Termux, kodi-share stop, then kodi-share.

## 1.64 – Finished downloads go to the Xbox even with Sortovia closed
- **1.64.4**
  - Album art an earlier sort left behind on the phone now goes to its album in your library: Sortovia reads the folder's "Artist - Album" name and finds the album (as cover.jpg, unless the album already has a cover). The emptied folder is then removed from the phone.
  - Moving finished downloads to the Xbox by themselves looks at everything in Download/Torrents and Download/Real-Debrid once more, so those leftovers are picked up without you doing anything.
- **1.64.3**
  - Every picture in an album's folder now moves with the music, whatever it's called (before, only cover/folder/front/album.jpg did, so pictures like "cover (1).jpg" were left behind). When an album has no cover.jpg, its main picture becomes cover.jpg, so Kodi shows it as the album art.
- **1.64.2**
  - The phone no longer reserves a download's full size before it arrives, so many downloads at once can't fill the phone. It now runs 12 at a time.
  - Real-Debrid files go to the front of the phone's queue, so they don't wait behind torrents that have no peers.
  - Needs the phone helper updated: in Termux, kodi-share stop, then kodi-share.
- **1.64.1**
  - A torrent Real-Debrid has been fetching for 30 minutes with no progress is taken off Real-Debrid and downloaded as a torrent instead (BiglyBT or the phone), so it can't sit at "Real-Debrid is fetching it" for ever.
  - Real-Debrid downloads going to the phone no longer wait behind one downloading on the Xbox: the phone runs several at once. The waiting line shows a download that's moving rather than a stuck one.
  - Fixed: moving finished downloads to the Xbox by themselves couldn't find the phone (it looked for it by a placeholder name), so nothing was moved.
  - Fixed: Sortovia stopped with an error when a torrent client's address pointed at something that isn't its web remote (for example BiglyBT's torrent port). It now says to check the port.
- **1.64.0**
  - Moving finished downloads to the Xbox now runs as a Kodi background service: it starts with Kodi and keeps going while you watch something, with no need to open Sortovia. It looks at the phone every ten minutes, and every two minutes while something is downloading. If the phone isn't around, it waits and looks again later.
  - The switch is still **Downloads > Move finished downloads to the Xbox by themselves**.

## 1.63 – Finished downloads go to the Xbox by themselves
- **1.63.0**
  - While Sortovia is open, the Xbox looks at the phone every two minutes. When a torrent or a Real-Debrid download has finished, it's sorted onto the Xbox with the settings of your last sort, in the background. A Real-Debrid album waits until all of its files are there. Anything already in your library is kept, never replaced. Each download is tried once, so something the sort leaves behind isn't tried over and over.
  - Turn it off or on in **Downloads > Move finished downloads to the Xbox by themselves**.

## 1.62 – Torrents through BiglyBT on the phone
- **1.62.0**
  - With BiglyBT on the phone added as a torrent client (address http://phone:<its port>/transmission/rpc), it takes over the phone's torrents: **The phone** in every torrent choice, and Real-Debrid's fallback, now mean BiglyBT. Termux's own downloader keeps the Real-Debrid files. That way your VPN's split tunnelling can cover BiglyBT alone.
  - **Downloads** lists BiglyBT's torrents with the rest, in the same groups, with Pause, Carry on and Remove. **Pause all** and **Real-Debrid takes the ones it already has** include them.
  - A torrent BiglyBT has finished is moved from Download/BiglyBT into Download/Torrents and taken off BiglyBT, so **Sort the finished downloads** picks it up. A half-done one is never sorted.

## 1.61 – Real-Debrid for the queue, BiglyBT, several torrents at once
- **1.61.1**
  - A torrent client on the phone (such as BiglyBT) can have **phone** as its address, e.g. http://phone:9093/transmission/rpc. Sortovia fills in the phone's address each time, so it keeps working when the hotspot's address changes.
- **1.61.0**
  - **Downloads** has **Real-Debrid takes the ones it already has**: it checks the torrents waiting on the phone, and the ones Real-Debrid already has download from Real-Debrid instead. The rest stay on the phone's queue.
  - **Real-Debrid > My torrents**: tick several and they all download at once, each in its own folder. Ones Real-Debrid hasn't finished download by themselves when they're ready.
  - Sending search results now offers **Real-Debrid first, and what it can't get goes to** each torrent client you added, such as BiglyBT.
  - **Torrent clients > Test a torrent client**: says whether it answers, and why not (for BiglyBT: turn on remote access, port 9091). A new client is tested as soon as you add it, and you can fix its address or password there.
  - The phone now really downloads 8 at a time: an aria2 left running by the older helper is switched over too, along with the public trackers.

## 1.60 – The phone's download queue keeps moving
- **1.60.0**
  - The phone downloads **8 at a time** instead of 2, so one slow torrent can't hold up the queue.
  - A torrent with no data for **5 minutes** goes to the back of the queue. After its first go and 3 more, it moves to a new **Failed - tried 3x** list in **Downloads**, where **Try again** (one or all) puts it back on the queue later, carrying on from what it has.
  - Torrents find peers faster: 12 of the steadiest free public trackers are added to every one, along with peers on your own network.
  - Search results sent to the phone always try **Real-Debrid first** when you're signed in; the phone downloads as a torrent only what Real-Debrid can't get.
  - Needs the phone helper updated: run the phone installer again (Downloads tells you if it's older).

## 1.59 – Downloads you can sort, resume and retry
- **1.59.0**
  - **Downloads** has buttons for each kind: **Waiting for peers**, **Downloading**, **Queued**, **Paused**, **Failed** and **Done**, each with how many. "Waiting" was the queue: the phone runs two at a time, and a torrent with no peers kept its place forever. Now one with no peers for 5 minutes moves to the back, so the others get going.
  - **Try again** on any failed download, and **Retry all failed**. Downloads that failed because the connection dropped are tried again by themselves, up to 3 times.
  - **Real-Debrid on the Xbox** keeps what it has downloaded when the connection or the phone's share goes down, and carries on from there. Downloads cut off by Kodi closing come back when you next open Sortovia.
  - A Real-Debrid download that finishes smaller than Real-Debrid said shows as **Failed**, so you can get it again.
  - **Packed albums** (one archive with a whole album) sent to the phone are unpacked into their folder before sorting. .rar needs Kodi's Archive support add-on; the screen says so if it's missing.
  - **Real-Debrid**: a whole album packed into one archive now says **packed: all N files** and downloads all of it, instead of showing as one song. When picking files, choose **Download all**, **Pick the ones I want** or **Pick the ones I don't want**, then one OK. Each torrent is checked right after sending, so a dead one is reported at once.
  - On the phone, run **kodi-share stop**, then **kodi-share**, once to get the new helper.

## 1.58 – File-host links, and torrents on the phone or your own client
- **1.58.5**
  - Moving music off the phone now offers **Also keep a copy in the phone's Music folder** for albums that came packed in an archive (.rar or .zip) too. Before, it only asked for plain files, so a packed album never asked. The Xbox unpacks the songs and sends them to Music/Artist/Album on the phone. On the phone, run **kodi-share stop**, then **kodi-share**, once to get this.
  - In the phone app, **Copy music from the Xbox** now puts songs straight into Music/Artist, with no From the Xbox folder. **Tidy up From the Xbox** moves copies you already have there (including a From the Xbox inside From the Xbox) up to their artist's folder and keeps their analysis.
- **1.58.4**
  - **Downloads on the phone** now says which folder a finished download is in: Download/Real-Debrid or Download/Torrents. Before, it always said Torrents.
  - **Sort the finished downloads** sorts whichever folder has something in it, and asks only when both do.
  - A torrent that's still finding peers to get its details now reads that way, instead of "[METADATA]...".
- **1.58.3**
  - Sending torrents to **the phone** now tries **Real-Debrid first**: what Real-Debrid can get, the phone downloads through Real-Debrid, and only the ones it can't get are downloaded as torrents on the phone. You can still pick **This Xbox through Real-Debrid**, **Torrent only** on the phone, or one of your own torrent clients.
  - When Real-Debrid can't get a torrent, it now goes straight to the phone by default, with no question. **Indexes and categories > Torrent clients** can change that.
- **1.58.2**
  - **Downloads on the phone > Sort the finished downloads** now says when nothing has finished downloading yet. Before, it said it couldn't reach the phone.
- **1.58.1**
  - **Pause a Real-Debrid download** on the Xbox and carry on later. While one runs, Sortovia's menu has **pause** (or **carry on**) next to **Stop**. The half-done file is kept and it carries on from where it got to.
  - **Real-Debrid > Download on**: choose whether the phone or this Xbox downloads what Real-Debrid unlocks. It starts on the phone, which is faster here, and you can also choose each time. On the phone, files go to Download/Real-Debrid.
  - **Downloads on the phone** (it was Torrents on the phone) shows torrents and Real-Debrid files together, and sorts either folder when they're done.
- **1.58.0**
  - **Real-Debrid > Get links from a web page**: give it a forum post, blog or release page, and it finds every Rapidgator, Nitroflare or other file-host link Real-Debrid can unlock. Tick them and they download to the drive. It uses Real-Debrid's own list of supported hosts, so new hosts work by themselves.
  - Download sites' **RSS feeds** work in **Search torrents** too. Add one under **Indexes and categories**; its posts show as "file-host links", and ticking one unlocks the links in the post, or on the page it links to.
  - **Torrents on the phone** (Downloads): when Real-Debrid can't get a torrent, the phone can download it, using aria2 in Termux. It's saved into Download/Torrents. Kodi shows progress, lets you pause, carry on or remove each one, and sorts the finished ones into your library. The phone needs aria2 once: in Termux type **pkg install aria2**.
  - **Your own torrent client**: add Transmission, qBittorrent, aria2, or BiglyBT or Vuze (they use the Transmission-style remote) on the phone or your network, under **Indexes and categories > Torrent clients**.
  - Search results can now go to Real-Debrid, the phone, or any client you added.
  - When Real-Debrid can't get a torrent, Sortovia asks where to download it instead. You can make it send it by itself to the phone or a client, or do nothing. Torrents it couldn't get in the background wait under **Real-Debrid > Couldn't get on Real-Debrid**.

## 1.57 – Torrent search, folders from your searches, and the TV library fixed for good
- **1.57.1**
  - **Indexes and categories > Add an index: a site's RSS feed** now takes a site's ordinary feed address. Sortovia reads the whole feed and keeps the items whose titles have your search words. A search feed with {q} where the words go still works too.
  - The feeds you added under **Real-Debrid > Add a feed** are searched too: in **Everything**, and in their own category, **My feeds**.
- **1.57.0**
  - **Search torrents** (Downloads, and in Real-Debrid): search many indexes at once by category, such as Music, Music videos, Movies, TV or Anime. Built in: Knaben, which searches many trackers at once, plus The Pirate Bay, Nyaa, Torrents-CSV and YTS. Tick results and Real-Debrid fetches them; then they download by themselves.
  - **Indexes and categories**: turn any index off, and add your own: Jackett or Prowlarr (Torznab), which reach almost any tracker, private ones too, or a tracker's search RSS address. Make your own categories (such as **My releases**) and choose which indexes each one searches.
  - **Download new torrents by themselves** (Real-Debrid): anything added to your account, from the phone, the website or another app, downloads as soon as Real-Debrid has it.
  - The phone app can now take **magnet links**: tap one anywhere on the phone, choose Sortovia, and it goes to Real-Debrid.
  - **Download from YouTube** is now always in Downloads. Before, it only showed when the welcome screen's phone question had been answered yes.
  - **Music and DJing** is now a folder inside **Tutorials**.
  - YouTube videos you download from a search go into a folder named after the search: "how to build a house" goes to **Tutorials/House building**. If a folder that means the same is already there, it's used instead, and a video Sortovia already recognises (a program, or a kind of music video) goes where it always did.
  - YouTube's **Downloads** list now shows the one downloading first, then the waiting ones in order, then the finished ones, newest first.
  - **TV library**: when Kodi scans your TV folder twice under two spellings (such as D:\\TV and D:/TV), every episode is listed twice and the whole folder can become one show with a wrong name, such as "TV Animal Farm". **Clean the library > TV** now stops the second scan, so this doesn't come back, and takes the wrong show out by itself. Sortovia also checks for this each time it opens. Only library entries change, never your files.
  - When you sort music from the phone, Sortovia asks whether to keep a copy in the phone's **Music** folder too (Music/Artist/Album).
  - **Library > Get tags from the phone** now asks which parts to write (key, tempo, genre, energy), and for each one whether to keep what a track's tag already has or replace it. It then lists every change before anything is written.

## 1.56 – Quicker library backups, and YouTube videos sorted by what they are
- **1.56.0**
  - **Library backups** now save only what changed: each movie, show and episode that was added, changed (such as a watched mark) or removed, plus a copy of Kodi's library database. That takes seconds. Kodi's own full export, which is slow, now runs once a week, or when you choose **Kodi library backup > Full backup now**. When nothing in the library changed, no backup is made at all.
  - A backup's progress now shows in the **top-right corner**, and **Back up the library now** runs in the background, so you can keep using Kodi. Cleaning the library says that Kodi's own progress is in the corner too.
  - **YouTube downloads about music and DJing** (beatmatching, beat grids, rekordbox, Serato, Mixed In Key, song structure, Ableton and so on) now go to a new **Music and DJing** folder, in **DJing**, **Making music**, **Music videos** or **DJ sets and mixes**. Add that folder in Kodi as a source to see it.
  - Many more YouTube lessons are now recognised ("How to...", "Explained", "Tips", reviews and demos), with new **Claude** and **Closet design** folders in Tutorials.
  - Before sorting YouTube downloads, the videos that still don't look like lessons or music are listed: tick any to sort anyway, and choose where they go (a Tutorials program, a Music and DJing kind, or **YouTube videos**).
  - New YouTube downloads keep their **channel, upload date and link**, inside the file and in Sortovia. **Download from YouTube > Look up channel and upload date for videos already downloaded** finds them for the videos you already have, and writes a small .nfo next to each one.
  - **Hold down a video in Tutorials or Music and DJing > YouTube video (Sortovia)** shows its channel and upload date, lists **more from that channel** to download, and finds **the rest of its series** (its playlist, or the channel's videos named the same way, such as "Step 1" to "Step 6"). Restart Kodi once if the option doesn't appear. The phone's YouTube service needs a restart too: stop kodi-share and start it again.
  - Fixed: sorting could stop with an error on a separate audio track (such as an .mka) whose language Sortovia couldn't read.

## 1.55 – Every genre in a tag, and clearer DJ tools
- **1.55.2**
  - **Library > Clean the library > TV** now finds a show Kodi made out of your whole TV folder (its episodes repeat your real shows') and offers to take just that entry out of the library. Your files and your other shows stay as they are.
- **1.55.1**
  - An opening or ending credits clip whose name doesn't say which show it's from (such as "NCOP One Reason.mkv") is now left where it is. Before, a clip in a download folder like **Videos** became a new show called "Videos", and Kodi's look-up turned that into a show you don't have.
- **1.55.0**
  - **Find genres** now reads every genre in a track's tag. A track tagged "Dubstep" and "Trap" shows both, at the start of the screen, and the screen's top line says what each artist or track is tagged with now.
  - The genre screen's colour key now names every source: release info from Discogs, Apple Music and Deezer, and tags from Last.fm and Audius.
  - After a look-up, the summary says how many tracks each source found, so a source that knew none of them (Audius often doesn't) is easy to see.
  - **Crossfade between songs** now also turns on crossfading between songs from the same album, and says that Kodi crossfades as a song ends on its own.
  - **Play a playlist in mixing order** now puts songs within 6% of each other's tempo next to each other before it looks at the key, counting half and double time (75 and 150 BPM match).
  - Where a song has no key, Sortovia now says the phone app can work it out: **Analyse the Xbox's music**, then **Send tags to the Xbox**, then **Library > Get tags from the phone**.

## 1.54 – Write your genres, playlists that show, and tags from the phone
- **1.54.0**
  - **Find genres** now writes the genres you chose into your MP3s, after you've seen what each track would get and said yes. Several genres go in as one text, such as "Dubstep / Riddim": Kodi lists each genre, and rekordbox and Serato show the whole text. Each file's old tag is saved first, so **File > Undo the last music tag fix** puts them back. Other formats, such as FLAC, aren't written yet.
  - **Playlists** that Sortovia makes are now saved as .m3u, which Kodi's **Music > Playlists** shows. Ones saved before as .m3u8 are renamed.
  - **Hold down a song or an album > Add to a playlist (Sortovia)** adds it to one of your playlists, or a new one. Restart Kodi once if the option doesn't appear.
  - **Library > Get tags from the phone** writes the keys, tempos, energy and genres the Sortovia phone app worked out into your MP3s. Kodi on the Xbox can't listen to music itself, so the phone does it over Wi-Fi. It only fills in what's missing unless you choose to replace, and the old tags can be put back.
  - In **DJ and playlists**, mixing order is better at finding the sections of a track.

## 1.53 – Genres for each track
- **1.53.0**
  - **Find genres** by **Album** now shows a screen for **each track**, so a crossover track can have different genres from its artist. Choosing by Artist works as before, with **Change one track** for single tracks.
  - Genres found that **aren't on your list** now show on the screen too, after yours. When you choose any, Sortovia offers to add them to your list.
  - Genres already in a track's tags start **ticked**.
  - Tracks with a featured or collaborating artist ("A feat. B", "A & B") also suggest the genres you chose for that artist, and start with them ticked.
  - Genres are now also looked up on **Apple Music**, **Deezer** and **Audius**, with no keys needed. Apple Music allows about 20 searches a minute, so a first look-up takes longer. Lookups are remembered, so repeat runs are quick.
  - **DJ and playlists** has two new orders: **Live set** (warms up, peaks about three quarters of the way through, then cools down) and **Peaks and valleys** (harder, then softer, again and again).

## 1.52 – DJ tools on the Xbox
- **1.52.0**
  - **DJ and playlists**, in *Library*, is a new menu.
  - **Play a playlist in mixing order** puts a saved playlist, or the music playing now, in **Key order**, **Build up** (softest first) or **Wind down**. Each song is in a key that mixes into the next. It can play the result now, save it as a new playlist, or both.
  - **What mixes after the song playing now** lists songs in a key next to it and within 6% of its tempo. Pick one and it plays next. **Hold down a song** in the music library for the same list. Restart Kodi once if the option doesn't appear.
  - **Crossfade between songs** switches Kodi's own crossfade on or off. Kodi can't match beats; the phone app's DJ mix can.
  - **Make a Kodi playlist from another playlist** reads a CSV export (Spotify through Exportify or TuneMyMusic), an M3U, a typed list or a Deezer link. It uses the songs you have, can put them in mixing order, and lists the ones you don't have.
  - Keys, tempos and energy come from the tags Mixed In Key (or rekordbox, Serato, Traktor) wrote. Sortovia reads them once. After retagging, use **Read keys and tempos again**.

## 1.51 – Play this music on your phone
- **1.51.0**
  - **Play this music on your phone**, in *Library*, lets the Sortovia phone app play and mix the songs in this music library over Wi-Fi. It turns on Kodi's web server with your phone share's password, then shows what to type in the app. If the web server is already on, its settings stay as they are.

## 1.50 – Choose genres for your music
- **1.50.0**
  - **Find genres (dry run)**, in *File*, looks up the tracks you pick on Discogs and Last.fm, then shows a screen of your genres for each artist. Orange came from Discogs, teal from Last.fm, and half of each from both. Genres found on both start on. A filled genre is on, and an outline is off.
  - Your choices are saved, and **Change one track** gives a single track its own genres. The report then shows what each track would get. **This version doesn't change your music files.**
  - Add your Discogs token, Last.fm key and genre list in *Settings > Music genres*.

## 1.49 – Every setting in one place
- **1.49.0**
  - **Every setting is now on Kodi's settings page for Sortovia.** **Settings** in Sortovia's menu opens it. Restart Kodi once if its labels look blank.
  - **Fix music tags** asks whether to choose by **Artist** or **Album**. A quick scan starts from Kodi's own list and reads only what you pick, so a big library doesn't slow it down.
  - Holding down an artist now reads only that artist's music. A new setting in *Music* skips the question.
  - **Set artist art from folders**, in *Library*, uses pictures such as `Music\Artist\artist.jpg` and `fanart.jpg`.
  - If Kodi's picture cache is set to a folder on your drive that doesn't exist, Sortovia creates it.

## 1.48 – Downloads and quicker tag fixes
- **1.48.0**
  - **Downloads** now holds **Transfer and sort**, YouTube and Real-Debrid.
  - **Fix music tags** moves to **File**, because it changes your files, and you can pick whole artists as well as single albums.
  - **Quick scan** doesn't ask your drive about files it already knows, so repeat runs are much faster. **Full scan** checks every file.
  - **Hold down an artist in Kodi's music library** to fix that artist's tags. Restart Kodi once if the option doesn't appear.
  - **Clean the library**, in *Library*, lets you pick TV, Movies or Music.

## 1.47 – A tidier menu
- **1.47.0**
  - **The menu is reorganised:** Sort my downloads, YouTube, Real-Debrid, File, Library, Settings, Help. **File** works on your files, and **Library** works on what Kodi lists.
  - **Organise my folders**, in *File*, replaces the separate tidy items. Tick TV, Movies, Music or Comics.
  - **Library** is split into Video, Music and Backups.
  - **Settings and Help are now separate,** and every setting is in Settings.

## 1.46 – Faster music fixes
- **1.46.0**
  - **Fix music tags** now asks once at the start, then runs tags, rescan, clean-up and album art on one progress bar.
  - **Files that haven't changed aren't read again,** so later runs are faster.
  - **Fixed songs appearing twice after a tag fix.**
  - A track with no year, or a year of 0000, takes its album's year.

## 1.45 – Music tags
- **1.45.5** After a music update, Sortovia checks art only on the albums that need it and shows progress, so the result appears much sooner.
- **1.45.4** **Rescan one album**, in *Kodi library*, brings one album's tag changes into the library without a full scan. **Set album art from folders** now shows progress while it checks your albums.
- **1.45.3** Safer music updates: Sortovia saves a copy of the music library before a rescan, and notices if Kodi can no longer show songs that are still in its database.
- **1.45.1**
  - **Restore the music library**, in *Kodi library*. It puts back a saved copy of Kodi's music library. No music files change.
  - After **Fix music tags**, Sortovia can update Kodi's library for you. It rescans only the folders that changed, removes songs whose files are gone, and sets album art from folders. It stops before removing anything if the library shrank.
  - **Fix music tags** shows progress while it finds your files, and **Check music art** also reports how much is in Kodi's music library.
- **1.45.0**
  - **Fix music tags (MP3)**, in *Kodi library*. It updates tags to ID3v2.4, joins albums Kodi shows as several, and links collaborations to each artist. You see every change first and pick the albums, the audio stays the same, and files stay where they are. You can undo it.
  - **Set album art from folders.** It uses the picture in an album's folder when Kodi shows no art, whatever the picture is called.
  - **Check music art** now shows progress, and clicking twice no longer starts it twice. It also lists albums Kodi shows as more than one.
  - The menu now stays on screen during an update, with no blank flash.

## 1.44 – Music
- **1.44.4** Better artist folders: a song credited to several artists goes under the first one, and an album with a guest on each track stays under its main artist instead of Various Artists. **Check music art** now names any image it finds in an album's folder.
- **1.44.3**
  - **Music already in folders under an artist now stays where it is,** such as `Music\Artist\Singles\2014 - Title\`. Dates at the start of a folder name are no longer mistaken for an artist.
  - **Check music art**, in *Kodi library*. It lists albums with no cover art and compares them with your backup from before a drive letter switch. It changes nothing.
- **1.44.2**
  - **Clean music library**, in *Kodi library*. It removes songs whose files are gone, and won't run while your drive looks missing.
  - The menu now comes back by itself after an update, instead of a blank screen.
  - The drive letter fix says when an up-to-date backup already exists, and doesn't make another. On an Xbox it now tells you how to restart Kodi from the Xbox menu.
- **1.44.1** Better music folders: a folder named after an artist now counts as the artist, not an album, and collaborations stay in that artist's folder.
- **1.44.0**
  - **Sortovia now sorts music.** Songs go to `Music\Artist\Album\03 - Title.mp3`, using the file's own tags, then its folders. Albums by several artists stay together under Various Artists, and cover art goes with the album. Podcasts, audiobooks, recordings and songs with no artist are left where they are. *Tidy my Music folder* sorts music you already have.
  - **The drive letter fix now includes your music library.** If you ran it on 1.43, run it again to bring your music over.

## 1.43 – Drive letter changes
- **1.43.0** **Drive letter changed? Fix the library**, in *Kodi library*. If your drive's letter changes, for example from E: to D:, Sortovia checks your files are on the new letter, saves a library backup for each letter, and points Kodi and Sortovia at the new one. Your shows, watched marks and resume points stay, and no videos are moved. Run it again whenever the letter changes.

## 1.42 – A new look
- **1.42.1** Sortovia's source code is now public at github.com/sortovia/sortovia, and bug reports go there too.
- **1.42.0** **Sortovia has its logo:** on its icon and Kodi backdrop, and in its full-window screens and web pages. Restart Kodi if the old icon still shows.

## 1.41 – YouTube test
- **1.41.0**
  - **The guide now points to the right cookie extension,** cookies.txt 1.0, which is marked for Firefox on Android.

## 1.40 – Easier to read, more options
- **1.40.0**
  - **A full window for messages, and a guide that scrolls slowly by itself**, one line at a time, so you never lose your place. OK pauses, Up and Down move, and Left and Right change the speed. The guide is now split into topics.
  - **Send a problem report to the developer.** Sortovia removes private details from Kodi's log, shows you what's in it, and only uploads it if you agree.
  - **Protect saved passwords and keys with a passcode**, in Settings.
  - **New options in Settings:** sort videos under 50 MB instead of skipping them, and turn renaming movie titles to your language on or off.
  - **Your phone is now a download source,** with steps in the guide for the Android app, Termux and iPhone (experimental).
  - **xbox-share is now kodi-share,** because not everyone has an Xbox. The old command still works.
  - **New folder names:** `SortoviaLogs` and `SortoviaBackups` on the phone, and `_Sortovia temp` on your drive. Earlier logs and phone backups stay in their old folders.
  - Messages say your language instead of English.

## 1.39 – Sortovia
- **1.39.1** **The daily library backup is skipped when nothing has changed**, which saves time and space. *Back up now* always runs.
- **1.39.0**
  - **Sortovia is now called Sortovia.** Your folders, settings and updates carry on as before.
  - **Real-Debrid downloads by itself.** Anything you send to Real-Debrid downloads automatically once it's ready, in the background. If Kodi closes, it carries on the next time you open Sortovia.
  - **My releases.** Add the feed of your own uploads from any site you use, tick releases, and they go to Real-Debrid. No sites are built in.

## 1.38 – Ready for everyone
- **1.38.1** **Settings you can read.** The settings page showed blank labels on the Xbox, so *Help & settings → Settings* is now a plain list in Sortovia's own menu. Select a line to turn it on or off.
- **1.38.0**
  - **A settings page.** Open it from *Help & settings → Settings* or Kodi's *Configure* button. You can turn update checks, the daily library backup, the phone helper and log copying on or off, and set your TMDb key.
  - **The phone is now optional.** The welcome screen asks whether you want to use one, and answering No hides the phone and YouTube options.
  - **No more network searches for a phone you haven't set up.** Sortovia used to look for a phone every time it opened. Now it only looks after you've set one up or when you ask it to.
  - **Messages fit any device**, not just an Xbox, and mention the companion app.
  - **A new guide and web page**, with install steps, a troubleshooting section and a list of what Sortovia connects to. The add-on also has an icon and an MIT licence file.

## 1.37 – Your device, QR sign-in
- **1.37.3** **Copies from the phone are no longer thrown away as "size mismatch (0 vs …)".** When the phone's share was busy, the check of the original's size failed and came back as 0, so a good copy was deleted (the originals were always kept). The size is now asked again after the copy. The companion app's own cause is fixed in app 0.1.5.
- **1.37.2** **Picking a folder on the phone opens the phone's Download folder.** Kodi's folder browser can't open a place that isn't a Kodi source, so it showed the Xbox's list instead. Sortovia now lists the phone's folders itself: pick one to go into it, *Use this folder* to choose it, and Back to go up. This works with kodi-share and the companion app.
- **1.37.1** **An Xbox is detected as an Xbox** (1.37.0 said Windows PC). Kodi's system info on the Xbox only says Windows, so the device model is now read from the top of Kodi's log ("Running on Microsoft Xbox One S"), with the Xbox's network name as a backup check. If you confirmed Windows PC before, it asks once more.
- **1.37.0**
  - **Your device:** Sortovia detects what Kodi runs on (Xbox, Windows, Android, Raspberry Pi/Linux, Mac, Apple TV, LG TV) and asks you to confirm it once, on the welcome screen or at the next start. Steps are fitted to it.
    - New in *Help & settings*: **How to add your folders to Kodi** (on the Xbox, typing the `win-lib://` path; elsewhere, Browse) and **Your device**.
    - On an Xbox, moves don't try to rename first, which never works there.
  - **Real-Debrid sign-in shows a QR code.** Scan it with your phone's camera, and Real-Debrid opens for this sign-in, so you just tap Allow. The code to type at real-debrid.com/device is still shown. The QR code is drawn on the device itself, and nothing is sent to a website.
  - **Free up space** (was "on the Xbox") works on any device.
    - Kodi's own temporary folders are explained: add-on install leftovers, the scraper's cache.
    - The list title says which backup is the newest, and that it's kept.

## 1.36 – One menu entry, backups on the drive
- **1.36.0**
  - **Sortovia shows once in Program add-ons** again (1.34 and 1.35 showed it twice). Opening it still checks for updates and backs up the library first, at most once every 10 minutes.
  - **Library backups are saved on the library drive** (`_Kodi library backups`) and the phone only, not on the Xbox's own storage. Old ones on the Xbox are cleared after the next backup.
    - *Restore a backup* gets the one you pick ready in Kodi's Home folder, because Kodi's Import library can't see the external drive.
    - *Remove old library backups* frees space, always keeping the newest.
  - **Convert .cbr comics:** choose which ones (all are ticked to start). **Cancel stops after the comic being done**, and the menu then offers to carry on with the rest later. Turning pages also lets you choose the comics.

## 1.35 – Real-Debrid, and the Xbox's storage
- **1.35.0**
  - **Real-Debrid:** a new menu category.
    - Sign in with a code on your phone (real-debrid.com/device), then pick from *My torrents*, add a magnet link, unlock a file-host link, or get a recent download again.
    - Files download straight to `E:\Downloads\Real-Debrid` in the background, with progress and Stop at the top of the menu. Then *Sort the Real-Debrid downloads*.
  - **Big temporary files go on the library drive** (`E:\_Sortovia temp`), not the Xbox's own small storage. This covers building .cbz comics and the library backup's export, which also writes every poster and fan art.
    - Turning comic pages failed with "no space left on device" because of this.
  - **Free up space on the Xbox** (*Help & settings*) shows what's using the Xbox's storage and clears leftovers: temporary files, old add-on downloads and older backups. Kodi's artwork cache is shown but kept.
  - Shorter folder-picker titles, so they aren't cut off.

## 1.34 – A tidier menu
- **1.34.1** Fixes and a new clean-up:
  - **Converting .cbr to .cbz works on the Xbox.** The pages were read fine, but copying the finished .cbz onto the drive failed ("copying the .cbz failed"). It now copies through Kodi's own temp folder path.
  - **Clean TV library** (in *Kodi library*) removes episode entries that aren't TV episodes: files in Movies, Tutorials or a set-aside folder (`_Replaced`, `_Unpacked`, `_No English`), or ones also listed as movies. Then Kodi removes entries whose files are gone. Files are never deleted, and a backup is made first.
  - "Remove wrong movie entries" is now **Clean movie library**, and it also lets Kodi remove entries whose files are gone.
- **1.34.0** **The menu is now a Kodi folder list, sorted into categories**, like other add-ons: *Sort my downloads*, *YouTube*, *Tidy my library folders*, *Kodi library* and *Help & settings*. Each entry has a short description. Opening Sortovia still checks for updates and backs up the library first. A sort that's running, or one to resume, shows at the top.
  - **Pause YouTube downloads:** pause one download or all of them in *Downloads*, and carry on later from where they got to.
  - **Tidy my TV folder / Tidy my Movies folder:** puts what's already there into the folders and names Kodi expects. You see the full list first, and nothing is replaced without asking.

## 1.33 – Comics
- **1.33.1** **Remove wrong movie entries:** under *Kodi library* on the start menu. It finds movies that are really TV episodes, for example "Cesium Hollow" left behind after the whole drive was scanned as Movies. It shows the list and removes them all at once. Only the library entries are removed, never the files, and a library backup is made first. The start menu item is now called "Kodi library: back up, restore, remove wrong movies".
  - The Comics "tidy the folder" line no longer names Ironclad. It only ever moves what's out of place.
- **1.33.0** New start menu item: **Comics: tidy folders, convert .cbr to .cbz, turn pages**.
  - **Tidy the folder:** loose comics go into their series folder, and near-duplicate folders like "Ironclad (2)" are merged into "Ironclad". PDFs that an old version filed in Comics (bills, manuals) can be moved to a Documents folder. You see the list first.
  - **Convert .cbr to .cbz:** Kodi opens a .cbz by itself, page by page. A .cbr needs the Archive support add-on to unpack it first, which is slow and sometimes fails. The .cbr is deleted only after the new .cbz checks out. New .cbr comics are converted while sorting (you can turn this off).
  - **Turn pages for a monitor on its side:** each JPEG page gets an orientation tag, so Kodi shows it turned. Nothing is re-encoded, and "Upright" undoes it. Try one comic first.

## 1.32 – Library backup
- **1.32.0** **Back up / restore my Kodi library** on the start menu.
  - A backup holds Kodi's own library export (shows, episodes, movies, watched marks and resume points) plus a copy of Kodi's database file.
  - It's saved on the Xbox (Home folder → Kodi library backups), on your library drive (`_Kodi library backups`) and on the phone (`Download/KodiSorterBackups`). The newest 5 are kept on the Xbox and the drive.
  - It **backs up by itself once a day** when Sortovia opens, in the background. An empty library is never backed up, so a good backup is never pushed out.
  - If the library **suddenly loses half its episodes or movies**, for example after changing a source's content type, it warns you and shows how to put the backup back (Kodi: Settings → Media → Library → Import library).
  - **YouTube search** shows when each video came out and how many views it has. A new menu item, **Search results order**, sorts by best match, newest, most viewed, longest or shortest. Search is also quicker, because it asks YouTube directly.

## 1.31 – YouTube download quality
- **1.31.4** **Downloads and search results fit on screen.** Each entry has two short lines: the title, then its progress or its length and channel. Nothing scrolls, so pressing down moves to the next entry straight away. A failed download has **Show the whole error**.
  - Search asks YouTube for 20 results instead of 25, which saves one slow request. If the phone's internet is very slow, it says so plainly instead of showing a long command.
- **1.31.3** **Opens faster, with a start-up screen.** It shows "Starting... Checking for updates" straight away instead of nothing. The logs go to the phone in the background while it checks for updates, so it's ready a few seconds sooner. **Cancel** skips the update check, and a second click while it's opening is ignored.
- **1.31.2**
  - **Sorting YouTube downloads goes straight to your default folder.** You choose it once, and change it under "Where sorted videos go" in the YouTube menu. Before, it asked every time, because it ignored Xbox drive paths.
  - **No library rescan** when a run only moved tutorials or comics. They aren't in Kodi's library.
  - Titles in the Downloads list no longer show boxes, and "｜｜" becomes " - " instead of "--".
- **1.31.1** Better at YouTube titles:
  - "walkthrough", "webinar", "quick start" and "getting started" count as tutorials.
  - Producer Pal goes to Ableton Live, Claude Desktop to Claude, and "20⧸20" or "2020 software" to 2020 Design.
  - Emoji and the downloader's look-alike characters (⧸ ｜ ：), which show as boxes on the Xbox, are removed from file names.
  - The preview shows names without %20 codes, and a skipped YouTube video gives the real reason instead of "too small".
- **1.31.0** **Download quality** in the YouTube menu: best up to 4K, 1080p (the default), 720p, 480p, or sound only (.m4a). Lower quality makes smaller files and uses less mobile data. The setting is kept on the phone, and each queued video remembers the quality it was queued with.

## 1.30 – Your language
- **1.30.1** Fixes:
  - **Scans crashed** in 1.30.0 (a mistake in the movie-title lookup). Fixed, and a new test now loads every add-on file.
  - **Import cookies now** in the YouTube menu, with a plain message: imported, already have them, or no file found. A note also pops up whenever new cookies are picked up.
  - Downloads YouTube sends in pieces show progress (pieces done, MB) instead of 0%.
  - Hidden folders (like `.adblocker_1dm`) are skipped when scanning.
- **1.30.0** Choose **your language** on the welcome screen or under Help → Your language. You can pick one or use **Kodi's language**.
  - Sortovia keeps videos with audio in that language. Ones without go to `_No Spanish` and so on, or are skipped or deleted as you choose.
  - It keeps subtitles in that language, and names movies by their title in that language (TMDb).
  - Untagged audio tracks only count as English when English is your language.
  - The YouTube cookie guide now explains how to add an extension from its file when **Add to Firefox** is greyed out.

## 1.29 – Companion app ready
- **1.29.1** Fixes from the first run on the Xbox:
  - **Library folders** show where the standard folders are (for example `E:\Movies`).
  - **The guide** no longer breaks sentences across lines.
  - A folder whose videos are already in Kodi's library is no longer reported as "not a Kodi video source".
- **1.29.0** Sortovia also finds the phone when it runs the new **Sortovia companion** Android app instead of kodi-share in Termux.

## Phone setup
- **YouTube helper (Nov 3):** dropped connections ("Did not get any data blocks") retry by themselves, up to 3 times per video, keeping what was already downloaded. Pieces are retried 30 times before that.

- **One-step install for the phone (Nov 2026):** paste one line into Termux. Ubuntu isn't needed any more. It installs the Wi-Fi share, the YouTube downloader and the `kodi-share` command, and keeps the password from an older setup. See the README, section 3.

## 1.28 – Can Kodi read your folder?
- **1.28.1** **Search & download from YouTube** and **Help** are on the start menu from the very first run, so you don't need to sort something first.
- **1.28.0** When you pick an existing TV or Movies folder, Sortovia checks it against Kodi's library:
  - how many videos Kodi already has,
  - whether the folder is a video source with the right content type,
  - which files have names Kodi can't read.

  If anything's wrong, it explains how to fix it and offers to **reorganize the folder into Kodi-style folders**, in place. It shows how many files would move and roughly how long that takes, and the usual preview comes first. Safe choices are used: it asks before replacing anything, skips the audio check, leaves NFOs and subtitles alone, and doesn't change "Same as last time".

## 1.27 – Use your existing library folders
- **1.27.0** Each kind (TV, Movies, Comics, Tutorials) can go into **a folder you already have**, with any name on any drive. You choose them on the welcome screen or under Help → My library folders. Nothing already in them is moved.
  - New files reuse your **existing show, season and movie folders**: *Sams Sandwiches* → your *Sam's Sandwiches*, *Season 01* → your *Season 1*, *Matrix 1999* → your *The Matrix (1999)*.
  - Years must agree, so *Doctor Who (2005)* never lands in *Doctor Who (1963)*.

## 1.26 – Welcome screen and Help
- **1.26.0** First run shows a **welcome screen**:
  - Choose **what to sort** (TV, Movies, Comics, Tutorials). Kinds you leave unticked are skipped and listed in the preview.
  - It offers to show **the guide** (this README) on the TV.
  - New **Help** menu item: the guide, the version history and "what to sort".
  - After each update, a short **what's new** note.

## 1.25 – Download from YouTube
- **1.25.0** New menu item, **Download from YouTube**:
  - Search YouTube or type a link (a video or a playlist) on the Xbox. The phone downloads it into `Download/YouTube` (up to 1080p, in a format the Xbox plays).
  - Uses a `cookies.txt` exported from your signed-in browser.
  - The queue shows live progress. You can stop or retry a download, then sort the finished videos straight into your library.

## 1.23 – 1.24 – Tutorials
- **1.24.0** You can sort straight from a YouTube download folder (NewPipe, Seal and others). A video there that names a known program is filed as a tutorial even without the word "tutorial". Anything else in that folder is left alone instead of being guessed as a movie.
- **1.23.1** Tutorial folders for Ableton Live, Claude Code, OpenClaw and 20/20 Design.
- **1.23.0** Tutorials go to `Tutorials\<program>\` (AutoCAD, Revit, SketchUp, Blender …) with their original names. Short tutorial videos are no longer skipped as samples.

## 1.22 – Quality tags, credits clips, separate audio
- **1.22.4** A separate audio track is only brought along when the video has no English audio of its own.
- **1.22.3** Separate audio tracks (`.mka/.ac3/.eac3/.dts`) go next to their video, so Kodi offers them as an extra track.
- **1.22.2** Opening/ending credits clips with a show name go to Season 00 instead of being skipped.
- **1.22.1** Checks that `.nomedia` files were really written.
- **1.22.0** New NFO choice: movie `.nfo` files with **quality tags** (codec, 10-bit, source, bit rate).

## 1.21 – Cleaner leftovers, English titles
- **1.21.3** `.nomedia` in `_Unpacked`, `_Replaced` and `_No English`, so Kodi's library scan skips them.
- **1.21.2** Exact duplicates of library files and junk files are cleared. URL-style names (`%5b…`) are decoded. Every action is counted in the report.
- **1.21.1** English titles for Russian movie names written in Latin letters (e.g. *Bolshoi Gorod 3* → *Road Deputies 3*).
- **1.21.0** Option to remove empty folders from the source. It now says when movie titles weren't checked, and offers to set up the TMDb key.

## 1.20 – Subtitle languages
- **1.20.1** Shows progress for the steps after the scan (matching subtitles, checking the library).
- **1.20.0** Keep only the subtitle languages you choose. The others are deleted or parked.

## 1.19 – Destination folders
- **1.19.1** Much faster when moving many small files (subtitles).
- **1.19.0** The destination can be the Movies or TV folder itself. The other kinds go to the folders next to it.

## 1.18 – Comics and movie titles
- **1.18.0** Comics go into series folders. Movies named in another language get their English title (TMDb).

## 1.17 – Subtitles
- **1.17.0** Subtitles go to `Subs\` next to their video. Subtitles named only by language are matched to the right video. Release folders that were sorted earlier get tidied up.

## 1.15 – 1.16 – NFO files
- **1.16.1** Clearer warning when the destination is the Movies or TV folder.
- **1.16.0** Release `.nfo` files are used to tell a video's audio language when the file itself doesn't say.
- **1.15.0** Release NFOs become Kodi `.nfo` files (IMDb links). Leftovers are tidied and empty folders removed.

## 1.13 – 1.14 – Library tools
- **1.14.1** View any text or NFO file (old DOS art shows correctly).
- **1.14.0** **Where to watch**: per season, whether a show is on your services, free, or available to buy or rent (TMDb, free key).
- **1.13.0** **Find missing episodes** in your Kodi TV library (TVmaze). The report is saved to the phone.

## 1.12 – Phone and Xbox fixes
- **1.12.10** PDFs and EPUBs only count as comics inside a Comics or Manga folder (no more bills filed as comics).
- **1.12.9** Updates download as soon as they're released.
- **1.12.8** Sends the log when opened during a background move.
- **1.12.7** Guards against picking the TV folder as the destination. Files already in place are left alone.
- **1.12.6** Resume never deletes a finished copy.
- **1.12.5** Sort a drive in place (source = destination).
- **1.12.4** Finds the phone on the hotspot by itself.
- **1.12.3** Asks for the kodi-share password at start-up.
- **1.12.2** Choose **Stop now** or **Stop after this file**.
- **1.12.1** Works with the Xbox's drives, which can't rename files: copies go straight to the final name.
- **1.12.0** Kodi's logs are sent to the phone automatically.

## 1.9 – 1.11 – Background moves and the phone
- **1.11.1** Shows each step after a copy, so a hang can be traced.
- **1.11.0** Progress bar for each file (GB done, speed, time left). You can stop in the middle of a file.
- **1.10.0** Read downloads from the phone over Wi-Fi (kodi-share), or from a USB drive on the phone (FTP).
- **1.9.0** Moves run in the background while Kodi stays usable.

## 1.4 – 1.8 – Self-update, archives, resume
- **1.8.0** Full run report in Kodi's log.
- **1.7.x** OVAs and specials go to Season 00. Videos inside `.zip/.rar/.7z` are unpacked. An unfinished run can be resumed. The last settings are remembered. More reliable update checks. Clearer scan counts.
- **1.5.x** **Checks for updates** on every start and installs them. Notes are listed once per show. Textless openings are skipped.
- **1.4.0** "Scan finished" menu, scan progress, and scans that can be stopped and carried on.

## 1.0 – 1.3 – First versions
- **1.3.1** Version number shown in the dialog titles.
- **1.3.0** Fansub anime names (*Tinman Meadow*, *Paragon*) sort correctly. The add-on and the command-line tool share the same naming rules.
- **1.2.1** First Kodi add-on for the Xbox: TV, Movies and Comics with a preview, English-audio check and duplicate handling.
- Command-line `kodi_sort.py` with tests.
