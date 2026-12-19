+++
author = "Lonus"
title = "OBS에서 프로그램별 오디오 분리하기"
slug = "obs-split-audio-guide"
date = "2022-06-11"
description = "OBS에서 프로그램별로 오디오를 분리해 생방송에는 음악이 들리고 Twitch 다시보기에서는 빠지도록 설정하는 방법입니다."
tags = [
    "obs",
    "audio",
    "win-capture-audio",
]
categories = [
    "Guide",
    "Streaming",
    "OBS",
]
series = ["OBS Guide"]
aliases = ["migrate-from-gist"]
image = "obs-studio.jpeg"
+++
<!--adsense-->
## **준비물** {#what-you-need}

1 - OBS Studio

2 - 프로그램별로 오디오를 분리하는 플러그인인 win-capture-audio입니다. 아래 링크에서 내려받을 수 있습니다.

> https://github.com/bozbez/win-capture-audio/releases/download/v2.2.3-beta/win-capture-audio-2.2.3-beta-setup.exe

## 설치 및 사용 방법 {#installation-and-usage}

OBS를 종료한 상태에서 내려받은 설치 파일을 실행하세요. 설치는 금방 끝납니다. OBS를 다시 열고 소스를 추가해 보면 `Application Audio Output Capture`라는 항목이 새로 보일 겁니다.

![OBS 소스 추가 메뉴의 Application Audio Output Capture 항목](image1.png)

## 오디오 소스 추가하기 {#adding-the-audio-sources}

> 소스 하나에 여러 프로그램을 넣을 수 있으니 용도별로 묶어 소스를 만드는 걸 추천합니다. 저는 아래처럼 나눴습니다.
>
> ![용도별로 나눈 오디오 소스](image2.png)
>
> 여기서 꼭 필요한 게 `Music - Audio` 그룹입니다. **Spotify**나 **Google Chrome(Nightbot 또는 YouTube)**처럼 방송에 음악을 내보내는 프로그램을 한데 모아 두면 다시보기용 오디오 트랙에서 음악만 빼기 쉽습니다.
>
> 장면마다 오디오 소스를 일일이 추가하기 번거롭다면 오디오 전용 장면을 하나 만들어 보세요. 사용할 오디오 소스를 전부 넣고 다른 장면에서는 그 장면을 소스로 추가하면 됩니다. 그다음부터는 오디오 전용 장면에 소스 하나만 추가해도 연결된 각 장면의 믹서에 자동으로 반영됩니다.

![*오디오 소스만 모아 둔 장면*](image3.png)

![*Gaming 장면에 Audio 장면을 소스로 추가한 모습*](image4.png)

### **프로그램 추가하기** {#add-your-programs}

프로그램이나 게임을 추가하는 방법은 두 가지입니다.

1. **현재 실행 중인 세션에서 추가하기**. 목록에 Discord나 Spotify처럼 플러그인이 감지한 프로그램이 표시됩니다. 원하는 프로그램을 선택하고 `Add Executable`을 클릭하세요. 같은 오디오 소스에 프로그램을 여러 개 넣어도 됩니다.

   ![현재 실행 중인 프로그램을 선택해 추가하는 화면](image5.png)

2. **실행 파일 목록 옆의 `+`로 추가하기**. 원하는 프로그램이 `Session` 메뉴에 없다면 실행 파일 이름을 직접 입력할 수 있습니다. 예를 들어 **Google Chrome**이 목록에 없다면 `+` 버튼을 누르고 `chrome.exe`를 입력한 뒤 **OK**를 누르세요. **Executables** 목록에 추가됩니다.

   ![실행 파일 이름을 직접 입력하는 화면](image6.png)

> **중요! OBS 안에서 브라우저 소스로 재생하는 클립이나 알림에서도 소리가 납니다. 시청자에게 이 소리를 들려주려면 OBS 자체도 오디오 소스에 추가하세요.**

프로그램이 **Session** 메뉴에 없고 실행 파일 이름도 모르겠다면 `작업 관리자`의 `세부 정보` 탭을 확인하세요. Windows 키를 누르고 작업 관리자를 검색하면 됩니다. 여기서 `chrome.exe` 같은 실행 파일 이름을 볼 수 있어요. 보통은 `프로그램이름.exe`이지만 Apex Legends의 `r5apex.exe`처럼 전혀 다른 경우도 있습니다.

<!--adsense-->

**참고로 리그 오브 레전드는 조금 다릅니다.**

리그 오브 레전드는 `LeagueClientUxRender.exe`와 `League of Legends.exe`를 둘 다 추가해야 합니다. 첫 번째는 **클라이언트** 소리이고 두 번째는 게임에 들어갔을 때 들리는 소리입니다. 클라이언트를 열고 실제 게임에 들어가면 각각 세션 목록에 나타납니다. 두 번째는 사용자 설정 게임이나 연습 모드에서 설정해도 됩니다.

<!--adsense-->

## **Twitch 다시보기에 저장할 오디오 설정하기** {#telling-twitch-which-applications-audio-you-want-to-get-saved-in-the-vod-audio}

OBS 설정에서 `Output Mode`를 **Simple**에서 **Advanced**로 바꾸세요. `Audio Track` 아래에 `Twitch VOD Track` 옵션이 나타나면 체크합니다. 기본값은 `2`번 트랙입니다. 그대로 둬도 되고 다른 번호를 골라도 되지만 생방송에 쓰는 `Audio Track`과는 다른 번호를 선택하세요.

![Twitch VOD Track을 2번으로 설정한 화면](image7.png)

## 다시보기 트랙에서 소스 제외하기 {#disabling-audio-track-}

옵션을 켜고 오디오 소스를 모두 추가했다면 이제 다시보기에 남기고 싶지 않은 소스에서 `2`번 트랙을 해제하면 됩니다.

> 앞에서 `Music - Audio` 소스를 따로 만든 이유가 바로 이겁니다.

오디오 소스 옆의 톱니바퀴를 누르고 `Advanced Audio Properties`를 엽니다.

![고급 오디오 속성 메뉴](image8.png)

새 창에 모든 오디오 소스와 각 소스에 연결된 오디오 트랙이 표시됩니다.

![오디오 소스별 트랙 설정](image9.png)

`Tracks` 아래에 번호와 체크박스가 보이시나요? 앞에서 `Twitch VOD Track`을 기본값인 `2`번으로 뒀으니 `Music - Audio` 행에서 `2`번만 해제합니다. 다시보기에서 빼고 싶은 다른 소스도 같은 방법으로 설정하세요.

![Music - Audio에서 2번 트랙만 해제한 모습](image10.png)

> 주의할 점은 Twitch 다시보기용으로 지정한 트랙만 해제해야 한다는 겁니다. 생방송용 트랙까지 해제하면 방송 중에도 시청자에게 해당 소리가 들리지 않습니다.

이제 생방송에서는 음악이 들리지만 다시보기에는 음악이 남지 않습니다.

나중에 별도로 저장한 오디오를 다른 버전의 영상에 넣을 때는 프레임 레이트도 확인하세요. 한쪽이 23.976fps이고 다른 쪽이 24fps라면 {{< post-link "sync-audio-ffmpeg" "FFmpeg으로 오디오 속도를 조절" >}}해야 할 수도 있습니다.

<!--adsense-->
