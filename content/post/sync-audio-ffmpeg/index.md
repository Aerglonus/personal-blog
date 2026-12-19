+++
author = "Lonus"
title = "How to sync audio from a 23.976 fps video to a 24 fps video with FFmpeg"
date = "2026-12-18"
draft = false
description = "How to use FFmpeg to fix audio that slowly goes out of sync when going from 23.976 to 24 fps and vice versa."
tags = ["ffmpeg", "ffprobe", "audio", "windows"]
categories = ["Guide", "Audio"]
image = "ffmpeg-audio-sync.png"
+++
<!--adsense-->

> **TLDR:** If you have the audio from the **23.976 fps** version of a movie and want to add it to the **24 fps** version, open PowerShell in the folder where you have the audio and run the following command.

```powershell
ffmpeg -i ".\latino.eac3" -map 0:a:0 -vn -af "atempo=1.001" -c:a pcm_s24le ".\latino_24fps.w64"
```

If you're doing it the other way around, **24 fps to 23.976 fps**, use `atempo=0.999000999`.

## Reason why....

Let's say I have a movie in English and I want to add the Latin American Spanish audio to it. I get the audio from another version of the same movie, add it to the video and play the first couple of minutes to make sure everything is in sync.

So far so good, but if I skip to the end of the movie I can see the person finish talking and a couple of seconds later I can still hear them talking.

Now if I change the audio delay in the player to fix that last part and go back to the beginning of the movie, guess what's out of sync now?

In this case the video where I got the Spanish audio from runs at **23.976 fps** and the one I want to add it to runs at **24 fps**. For every hour of the 24 fps video the Spanish audio takes an extra **3.6 seconds** to get to the same scene. That's a little over 7 seconds for a 2 hour movie.

{{< notice warning >}}Check that both versions have the same cut. If the audio is off by the same amount throughout the movie, adjust the delay. If everything is in sync up until a particular scene and all of a sudden it's off, check for a missing scene or an extra intro before changing the speed.{{< /notice >}}

<!--adsense-->

## Checking the audio

For this I'm using [FFmpeg](https://ffmpeg.org/download.html) and FFprobe. In my case I already have the Spanish audio in a separate file called `latino.eac3`.

First I want to know how many channels the audio has and the sample rate so I can compare them once I'm done.

```powershell
ffprobe -v error -select_streams a:0 -show_entries stream=channels,channel_layout,sample_rate -of default=noprint_wrappers=1 ".\latino.eac3"
```

You might be wondering how I know the audio is 23.976 fps if there's nothing in there that says 23.976. That's the frame rate of the **video** I got the audio from. If you still have that file you can check it with the following command.

I run it once per video, replacing `spanish.mkv` and `english.mkv` with the filenames I have in the folder.

```powershell
ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of default=noprint_wrappers=1 ".\spanish.mkv"
ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of default=noprint_wrappers=1 ".\english.mkv"
```

In this example I'd expect `24000/1001` for the Spanish version and `24/1` for the English one.

## Where did I get 1.001 from?

The funny thing is that if you open the calculator and divide 24 by 23.976 you get `1.001001001...`.

Remember the `24000/1001` we got from FFprobe? That's where the difference comes from. **23.976** is the rounded number. So to get the value for [atempo](https://ffmpeg.org/ffmpeg-filters.html#atempo) I divide the frame rate of the video I'm adding the audio to by the frame rate of the video I got it from.

```text
23.976 to 24 fps   -> 24 / (24000 / 1001) = 1.001
24 to 23.976 fps   -> (24000 / 1001) / 24 = 0.999000999...
```

### Know the command!

Going back to the command at the beginning of the post, here's what I'm using.

- `-i ".\latino.eac3"` is the file with the Spanish audio.
- `-map 0:a:0` selects the first audio track of the first file. If you're using the movie directly and Spanish is the second audio track change it to `-map 0:a:1`.
- `-vn` leaves out the video. You can omit this if you already have the audio in a separate file.
- `-af "atempo=1.001"` speeds up the audio by 0.1% while keeping the pitch the same.
- `-c:a pcm_s24le` saves the audio as uncompressed 24 bit PCM. I'm using a Wave64 file (`.w64`) since a couple of hours of multichannel audio can easily go over the 4 GB limit of a regular WAV file.

If you're used to the track numbers in my [OBS Split Audio Guide]({{< relref "/post/obs-split-audio" >}}), watch out for the numbering here. OBS starts at track 1 and FFmpeg counts audio streams from 0. Check which tracks actually made it into the file before picking one with `-map`.

<!--adsense-->

## Checking the new file

If you skipped the TLDR, here's the conversion again. The second command checks the duration, channel layout and sample rate.

```powershell
ffmpeg -i ".\latino.eac3" -map 0:a:0 -vn -af "atempo=1.001" -c:a pcm_s24le ".\latino_24fps.w64"
```

```powershell
ffprobe -v error -select_streams a:0 -show_entries stream=channels,channel_layout,sample_rate:format=duration -of default=noprint_wrappers=1 ".\latino_24fps.w64"
```

### Trying it with a minute of audio

If you don't have a movie handy, here's how I got the numbers below. I generated a minute of audio with 8 channels and ran the same conversion in a separate folder. It's a test tone so there's no need to play it.

```powershell
ffmpeg -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=60" -ac 8 test.flac
ffmpeg -i test.flac -map 0:a:0 -vn -af "atempo=1.001" -c:a pcm_s24le test_24fps.w64
ffprobe -v error -select_streams a:0 -show_entries stream=channels,channel_layout,sample_rate:format=duration -of default=noprint_wrappers=1 test_24fps.w64
```

Here's what I got with FFmpeg 8.0.1.

```text
sample_rate=48000
channels=8
channel_layout=7.1
duration=59.940958
```

Same 8 channels, same sample rate and the audio is now about 60 milliseconds shorter. If you were to play just that minute you could easily miss it.

## What if the audio is from the 24 fps version?

I'll use the 24 fps test file I just created and slow it back down. If you're doing this with your own audio, replace `test_24fps.w64` with your original 24 fps track.

```powershell
ffmpeg -i test_24fps.w64 -map 0:a:0 -vn -af "atempo=0.999000999" -c:a pcm_s24le test_23976fps.w64
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 test_23976fps.w64
```

I got `59.997729` seconds. Pretty close to the minute I started with.

### Invalid PCM packet when converting to AAC

Now here's where I ran into an issue with the Korean audio. I had the original `korean_wavve.w64` from the 24 fps version, slowed it down to match the 23.976 fps video and saved it as another `.w64` file. Here's what that two step conversion looks like.

```powershell
ffmpeg -i ".\korean_wavve.w64" -af "atempo=0.999000999" -c:a pcm_s24le korean_intermediate.w64
ffmpeg -i korean_intermediate.w64 -c:a aac -b:a 192k korean_intermediate.m4a
```

When FFmpeg read the second Wave64 file to convert it to AAC I got the following error.

```text
Invalid PCM packet, data has size 2 but at least a size of 6 was expected
```

Where did the 6 come from? This time the audio was stereo and 24 bit. That's 3 bytes for the left channel and 3 for the right one.

First I checked the original file. This decodes the audio without saving anything. In my case it finished without printing any errors.

```powershell
ffmpeg -v error -i ".\korean_wavve.w64" -f null -
```

Then I tried saving the slowed down audio as raw PCM and encoding that to AAC. These settings are for my **48 kHz, 24 bit stereo** track. Raw PCM has no header so I had to tell FFmpeg how to read it back.

```powershell
ffmpeg -i ".\korean_wavve.w64" -af "atempo=0.999000999" -c:a pcm_s24le -f s24le korean_test.raw
ffmpeg -f s24le -ar 48000 -ac 2 -i korean_test.raw -c:a aac -b:a 192k korean_test.m4a
```

That worked too. So why was I even creating a second `.w64` file if all I wanted was the AAC audio?

I went back to the **original** file and did both things in one go.

```powershell
ffmpeg -i ".\korean_wavve.w64" -af "atempo=0.999000999" -c:a aac -b:a 192k ".\korean_wavve_23.976fps.m4a"
```

I'm still using the same `atempo` value. The only thing I changed was the output. With `-c:a aac -b:a 192k` I get an `.m4a` file with AAC audio at a target bitrate of 192 kbps and I skip the intermediate Wave64 file altogether.

### So where did those 2 bytes come from?

I was able to reproduce the same error with FFmpeg 8.0.1 using just a second of 24 bit stereo audio and one extra sample per channel. No speed adjustment involved.

```powershell
foreach ($n in 48000, 48001) {
    ffmpeg -v error -f lavfi -i "sine=frequency=440:sample_rate=48000" -af "atrim=end_sample=$n" -ac 2 -c:a pcm_s24le "$n.w64"
    $bytes = [IO.File]::ReadAllBytes((Resolve-Path "$n.w64").Path)
    $payload = [BitConverter]::ToInt64($bytes, 120) - 24
    Write-Output "$n samples per channel, expected $($n * 6) bytes, got $payload"
    ffmpeg -v error -i "$n.w64" -f null -
}
```

For these two tiny files the data chunk size starts at byte offset 120 and includes 24 bytes for the chunk header. That's where the subtraction comes from. Other Wave64 files can have a different layout.

If you want to see those bytes yourself, the same [xxd command I used to inspect a photo]({{< relref "/post/extract-binary-from-photo#using-xxd-command" >}}) works on audio files too. With `xxd` installed, run `xxd -s 120 -l 8 48001.w64` to see just the eight bytes I read in PowerShell.

| Samples per channel | Expected audio size | Audio size in the Wave64 header |
| --- | ---: | ---: |
| 48,000 | 288,000 bytes | 288,000 bytes |
| 48,001 | 288,006 bytes | 288,008 bytes |

The second file had two extra zeros at the end to bring the size up to a multiple of 8 bytes. The header counted those padding bytes as audio, so when FFmpeg read the file back it tried to decode those last 2 bytes on their own. That's what happened in the test file and it's likely what happened with the Korean audio as well.

## Checking the sync

And that's it. Once I load the new audio in the player I like to find a door closing or someone clapping near the beginning of the movie and check another scene towards the end. It's a lot easier to tell when a door is supposed to make a noise than trying to match the Spanish dub to someone speaking English.

<!--adsense-->
