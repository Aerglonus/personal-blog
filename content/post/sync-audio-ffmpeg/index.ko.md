+++
author = "Lonus"
title = "FFmpeg으로 23.976fps 영상의 오디오를 24fps 영상에 맞추는 방법"
date = "2026-12-18"
draft = false
description = "23.976fps와 24fps 영상 사이에서 시간이 갈수록 어긋나는 오디오 싱크를 FFmpeg으로 맞추는 방법을 소개합니다."
tags = ["ffmpeg", "ffprobe", "audio", "windows"]
categories = ["Guide", "Audio"]
image = "ffmpeg-audio-sync.png"
+++
<!--adsense-->

> **요약** 영화의 **23.976fps** 버전에서 가져온 오디오를 **24fps** 버전에 넣으려면 오디오 파일이 있는 폴더에서 PowerShell을 열고 아래 명령어를 실행하세요.

```powershell
ffmpeg -i ".\latino.eac3" -map 0:a:0 -vn -af "atempo=1.001" -c:a pcm_s24le ".\latino_24fps.w64"
```

반대로 **24fps에서 23.976fps로** 바꿀 때는 `atempo=0.999000999`를 쓰면 됩니다.

## 왜 이 작업이 필요했을까?

영어로 된 영화에 중남미 스페인어 더빙을 넣고 싶다고 해볼게요. 같은 영화의 다른 버전에서 스페인어 오디오를 가져와 영상에 넣고, 싱크가 맞는지 처음 몇 분을 재생해 봅니다.

여기까지는 잘 맞아요. 그런데 영화 끝부분으로 건너뛰어 보니 화면 속 인물은 이미 말을 마쳤는데도 몇 초 동안 대사가 계속 들립니다.

그럼 플레이어에서 오디오 지연 시간을 조절해 마지막 장면에 맞춘 다음 처음으로 돌아가 보면 어떻게 될까요? 이번엔 앞부분이 어긋납니다.

이 예시에서 스페인어 오디오를 가져온 영상은 **23.976fps**이고 오디오를 넣을 영상은 **24fps**입니다. 24fps 영상에서 한 시간이 지날 때마다 스페인어 오디오는 같은 장면에 도달하는 데 **3.6초**가 더 걸려요. 두 시간짜리 영화라면 차이가 7초를 넘습니다.

{{< notice warning >}}두 영상의 편집본이 같은지 먼저 확인하세요. 처음부터 끝까지 똑같은 시간만큼 어긋난다면 지연 시간을 조절하면 됩니다. 특정 장면까지 잘 맞다가 갑자기 어긋난다면 속도를 바꾸기 전에 한쪽에만 있는 인트로나 빠진 장면이 있는지 확인하세요.{{< /notice >}}

<!--adsense-->

## 오디오 정보 확인하기

이번에는 [FFmpeg](https://ffmpeg.org/download.html)과 FFprobe를 사용합니다. 저는 스페인어 오디오를 이미 `latino.eac3`라는 파일로 따로 저장해 뒀습니다.

변환 후에 비교할 수 있도록 채널 수와 샘플 레이트부터 확인합니다.

```powershell
ffprobe -v error -select_streams a:0 -show_entries stream=channels,channel_layout,sample_rate -of default=noprint_wrappers=1 ".\latino.eac3"
```

그런데 출력 결과 어디에도 23.976이라는 숫자가 없는데 어떻게 23.976fps인지 알았을까요? 이 숫자는 오디오를 가져온 **영상**의 프레임 레이트입니다. 원본 영상이 남아 있다면 아래 명령어로 확인할 수 있어요.

`spanish.mkv`와 `english.mkv`를 실제 파일 이름으로 바꿔서 영상마다 한 번씩 실행합니다.

```powershell
ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of default=noprint_wrappers=1 ".\spanish.mkv"
ffprobe -v error -select_streams v:0 -show_entries stream=avg_frame_rate -of default=noprint_wrappers=1 ".\english.mkv"
```

이 예시에서는 스페인어 버전이 `24000/1001`, 영어 버전이 `24/1`로 나와야 합니다.

## 1.001은 어디서 나온 숫자일까?

재미있는 건 계산기를 열고 24를 23.976으로 나눠 보면 `1.001001001...`이 나온다는 겁니다.

아까 FFprobe에서 본 `24000/1001` 기억하시나요? 차이는 여기서 생깁니다. **23.976**은 반올림한 값이거든요. 그래서 [atempo](https://ffmpeg.org/ffmpeg-filters.html#atempo)에 넣을 값은 오디오를 넣을 영상의 프레임 레이트를 오디오를 가져온 영상의 프레임 레이트로 나눠서 구합니다.

```text
23.976 to 24 fps   -> 24 / (24000 / 1001) = 1.001
24 to 23.976 fps   -> (24000 / 1001) / 24 = 0.999000999...
```

### 명령어 뜯어보기

글 맨 위에서 사용한 명령어를 하나씩 살펴볼게요.

- `-i ".\latino.eac3"`는 스페인어 오디오가 들어 있는 입력 파일을 지정합니다.
- `-map 0:a:0`은 첫 번째 파일의 첫 번째 오디오 트랙을 선택합니다. 영화 파일을 바로 사용할 때 스페인어가 두 번째 오디오 트랙이라면 `-map 0:a:1`로 바꾸세요.
- `-vn`은 영상을 제외합니다. 오디오만 따로 저장한 파일이라면 생략해도 됩니다.
- `-af "atempo=1.001"`은 음높이를 유지하면서 재생 속도를 0.1% 높입니다.
- `-c:a pcm_s24le`는 오디오를 무압축 24비트 PCM으로 저장합니다. 다채널 오디오는 두어 시간만 돼도 일반 WAV 파일의 4GB 한도를 쉽게 넘어서서 저는 Wave64 파일(`.w64`)을 씁니다.

제 [OBS 오디오 분리 가이드]({{< relref "/post/obs-split-audio" >}})에서 보셨던 트랙 번호에 익숙하다면 여기서 주의하세요. OBS는 1번부터 시작하고 FFmpeg은 오디오 스트림을 0번부터 셉니다. `-map`으로 선택하기 전에 실제 파일에 어떤 트랙이 저장됐는지 확인하세요.

<!--adsense-->

## 변환한 파일 확인하기

맨 위의 요약을 건너뛰었다면 여기서 변환 명령어를 실행하세요. 두 번째 명령어로 재생 시간과 채널 구성, 샘플 레이트를 확인합니다.

```powershell
ffmpeg -i ".\latino.eac3" -map 0:a:0 -vn -af "atempo=1.001" -c:a pcm_s24le ".\latino_24fps.w64"
```

```powershell
ffprobe -v error -select_streams a:0 -show_entries stream=channels,channel_layout,sample_rate:format=duration -of default=noprint_wrappers=1 ".\latino_24fps.w64"
```

### 1분짜리 오디오로 테스트하기

당장 영화 파일이 없어도 아래 결과를 직접 확인해 볼 수 있습니다. 저는 별도 폴더에서 8채널 오디오를 1분 길이로 만들어 똑같이 변환했습니다. 테스트용 신호음이라 직접 들어볼 필요는 없어요.

```powershell
ffmpeg -f lavfi -i "sine=frequency=440:sample_rate=48000:duration=60" -ac 8 test.flac
ffmpeg -i test.flac -map 0:a:0 -vn -af "atempo=1.001" -c:a pcm_s24le test_24fps.w64
ffprobe -v error -select_streams a:0 -show_entries stream=channels,channel_layout,sample_rate:format=duration -of default=noprint_wrappers=1 test_24fps.w64
```

FFmpeg 8.0.1에서 나온 결과입니다.

```text
sample_rate=48000
channels=8
channel_layout=7.1
duration=59.940958
```

채널 수는 그대로 8개이고 샘플 레이트도 같은데 재생 시간은 약 60밀리초 줄었습니다. 이 1분만 들어서는 차이를 놓치기 쉽겠죠.

## 오디오를 24fps 영상에서 가져왔다면?

방금 만든 24fps용 테스트 파일의 속도를 다시 낮춰 볼게요. 본인 파일로 작업한다면 `test_24fps.w64` 대신 24fps 영상에서 가져온 원본 오디오를 넣으세요.

```powershell
ffmpeg -i test_24fps.w64 -map 0:a:0 -vn -af "atempo=0.999000999" -c:a pcm_s24le test_23976fps.w64
ffprobe -v error -show_entries format=duration -of default=noprint_wrappers=1 test_23976fps.w64
```

결과는 `59.997729`초였습니다. 처음의 1분과 거의 같네요.

### AAC 변환 중 발생한 Invalid PCM packet 오류

한국어 오디오를 작업하다가 여기서 문제가 생겼습니다. 24fps 버전의 원본 `korean_wavve.w64`를 23.976fps 영상에 맞게 느리게 만든 다음, 다른 `.w64` 파일로 저장했습니다. 두 단계로 나눠 변환하면 이렇게 됩니다.

```powershell
ffmpeg -i ".\korean_wavve.w64" -af "atempo=0.999000999" -c:a pcm_s24le korean_intermediate.w64
ffmpeg -i korean_intermediate.w64 -c:a aac -b:a 192k korean_intermediate.m4a
```

FFmpeg이 두 번째 Wave64 파일을 읽어 AAC로 변환하는 과정에서 아래 오류가 나왔습니다.

```text
Invalid PCM packet, data has size 2 but at least a size of 6 was expected
```

여기서 6은 어디서 나왔을까요? 이번 오디오는 24비트 스테레오라 왼쪽 채널에 3바이트, 오른쪽 채널에 3바이트가 필요합니다.

먼저 원본을 확인했습니다. 아래 명령어는 파일을 따로 저장하지 않고 오디오를 디코딩합니다. 제 경우에는 오류 메시지 없이 끝났습니다.

```powershell
ffmpeg -v error -i ".\korean_wavve.w64" -f null -
```

그다음에는 속도를 낮춘 오디오를 가공하지 않은 PCM 데이터로 저장한 뒤 AAC로 인코딩해 봤습니다. 아래 설정은 제 **48kHz, 24비트 스테레오** 트랙 기준입니다. 원시 PCM 파일에는 헤더가 없어서 다시 읽을 때 FFmpeg에 형식을 알려 줘야 합니다.

```powershell
ffmpeg -i ".\korean_wavve.w64" -af "atempo=0.999000999" -c:a pcm_s24le -f s24le korean_test.raw
ffmpeg -f s24le -ar 48000 -ac 2 -i korean_test.raw -c:a aac -b:a 192k korean_test.m4a
```

이 방법도 잘 됐습니다. 그런데 어차피 필요한 게 AAC 파일이라면 굳이 중간에 `.w64` 파일을 하나 더 만들 이유가 있을까요?

그래서 **원본** 파일로 돌아가 두 작업을 한 번에 처리했습니다.

```powershell
ffmpeg -i ".\korean_wavve.w64" -af "atempo=0.999000999" -c:a aac -b:a 192k ".\korean_wavve_23.976fps.m4a"
```

`atempo` 값은 그대로 두고 출력 형식만 바꿨습니다. `-c:a aac -b:a 192k`를 쓰면 목표 비트레이트가 192kbps인 AAC 오디오를 `.m4a` 파일에 바로 저장하니 중간에 Wave64 파일을 만들 필요가 없습니다.

### 그럼 2바이트는 어디서 나온 걸까?

FFmpeg 8.0.1에서 24비트 스테레오 오디오를 딱 1초 만들고 채널마다 샘플을 하나씩 더했더니 같은 오류를 재현할 수 있었습니다. 이번에는 속도도 바꾸지 않았습니다.

```powershell
foreach ($n in 48000, 48001) {
    ffmpeg -v error -f lavfi -i "sine=frequency=440:sample_rate=48000" -af "atrim=end_sample=$n" -ac 2 -c:a pcm_s24le "$n.w64"
    $bytes = [IO.File]::ReadAllBytes((Resolve-Path "$n.w64").Path)
    $payload = [BitConverter]::ToInt64($bytes, 120) - 24
    Write-Output "$n samples per channel, expected $($n * 6) bytes, got $payload"
    ffmpeg -v error -i "$n.w64" -f null -
}
```

이 작은 테스트 파일 두 개에서는 데이터 청크의 크기가 파일 시작점에서 120바이트 떨어진 위치에 기록돼 있습니다. 이 값에는 청크 헤더 24바이트가 포함돼 있어서 그만큼 뺐습니다. 다른 Wave64 파일은 구조가 다를 수 있어요.

직접 바이트를 보고 싶다면 제가 [사진 파일을 살펴볼 때 사용한 xxd 명령어]({{< relref "/post/extract-binary-from-photo#using-xxd-command" >}})를 오디오 파일에도 쓸 수 있습니다. `xxd`가 설치돼 있다면 `xxd -s 120 -l 8 48001.w64`를 실행해 보세요. PowerShell에서 읽은 8바이트만 볼 수 있습니다.

| 채널당 샘플 수 | 예상 오디오 크기 | Wave64 헤더에 기록된 오디오 크기 |
| --- | ---: | ---: |
| 48,000 | 288,000바이트 | 288,000바이트 |
| 48,001 | 288,006바이트 | 288,008바이트 |

두 번째 파일 끝에는 크기를 8의 배수로 맞추려고 값이 0인 바이트가 두 개 붙어 있었습니다. 헤더에는 이 패딩까지 오디오 크기에 포함돼 있었고, FFmpeg이 파일을 다시 읽으면서 마지막 2바이트만 따로 디코딩하려다 오류가 났습니다. 테스트 파일에서는 이렇게 확인했고 한국어 오디오에서도 같은 일이 일어났을 가능성이 큽니다.

## 싱크 확인하기

이제 새 오디오를 플레이어에 불러오면 됩니다. 저는 영화 초반에 문이 닫히거나 누군가 박수를 치는 장면을 찾고 끝부분에서도 비슷한 장면을 하나 더 확인합니다. 영어로 말하는 사람의 입 모양에 스페인어 더빙을 맞춰 보는 것보다 문이 닫히는 순간에 소리가 나는지 확인하는 게 훨씬 쉽거든요.

<!--adsense-->
