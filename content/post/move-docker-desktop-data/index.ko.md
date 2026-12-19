+++
author = "Lonus"
title = "Windows에서 Docker Desktop 데이터를 다른 드라이브로 옮기는 방법"
date = "2026-12-18"
draft = false
description = "Docker Desktop의 WSL2 데이터 디스크를 C 드라이브에서 D 드라이브로 옮기고 기존 컨테이너, 이미지, 볼륨이 그대로 있는지 확인합니다."
tags = ["docker","windows","wsl2"]
categories = ["Guide","Windows","Docker"]
image = "move-docker-desktop-data.png"
+++
<!--adsense-->

> **요약** Docker Desktop에서 **Settings > Resources > Advanced > Disk image location**으로 이동해 다른 드라이브의 빈 폴더를 선택하고 변경 사항을 적용하세요. 먼저 데이터를 백업하고 Docker가 이동을 마칠 때까지 기다리세요.

## 왜 이 작업이 필요했을까?

`compose.yaml`도 Dockerfile도 프로젝트 전체도 D 드라이브에 뒀습니다. 그런데 왜 이미지를 빌드할 때마다 C 드라이브의 여유 공간이 줄어들까요?

알고 보니 제 컴퓨터에서는 Docker Desktop이 아래 파일에 데이터를 저장하고 있었습니다.

```text
%LOCALAPPDATA%\Docker\wsl\disk\docker_data.vhdx
```

처음에는 PowerShell로 파일을 D 드라이브로 옮기고 심볼릭 링크를 만들어 Docker가 계속 원래 위치에서 파일을 찾을 수 있게 하려고 했습니다. 그때 메모해 둔 명령어 두 개입니다. 어디가 잘못됐는지 보이시나요?

{{< notice warning >}}이 명령어들은 실행하지 마세요. 경로가 서로 맞지 않아 주석으로 처리해 뒀습니다. Docker Desktop에서 디스크를 옮기는 방법은 아래에서 설명합니다.{{< /notice >}}

```powershell
# PowerShell
# Move-Item "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx" "D:\DockerData\docker_data.vhdx"
```

```bat
REM Command Prompt
REM mklink /D "%LOCALAPPDATA%\Docker\wsl\disk" "D:\WSL\Docker\disk"
```

저는 `docker_data.vhdx`를 **`D:\DockerData`**에 놓고 Docker에는 **`D:\WSL\Docker\disk`**에서 찾으라고 할 뻔했습니다. 이대로 했으면 컨테이너가 다 어디로 갔는지 한참 찾았겠죠.

그렇게 고민하고 나서 보니 [Docker Desktop에 이미 디스크를 옮겨 주는 설정이 있었습니다](https://docs.docker.com/desktop/features/wsl/).

## 실제로 옮겨지는 건 뭘까?

Compose 파일의 이 부분을 예로 들어 볼게요.

```yaml
services:
  blog:
    image: ghost:5
    volumes:
      - blog_data:/var/lib/ghost/content
      - ./themes:/var/lib/ghost/content/themes

volumes:
  blog_data:
```

- `blog_data`는 이름이 지정된 볼륨입니다. 기본 로컬 드라이버를 쓰면 파일이 Docker의 데이터 디스크 안에 저장됩니다.
- `./themes`는 Compose 파일과 같은 위치에 있는 폴더입니다. 이 폴더가 C 드라이브에 있다면 작업이 끝나도 여전히 C 드라이브에 있습니다.

테마만 옮기고 싶었다면 디스크 전체를 옮기느라 시간만 낭비했을 겁니다. 또 프로젝트가 Debian의 `/home` 아래에 있다면 Docker를 옮겨도 Debian 설치 위치는 그대로입니다.

모든 파일을 C 드라이브에 두고 삭제한 파일만큼 여유 공간을 되찾고 싶다면 먼저 {{< post-link "reclaim-wsl2-docker-space" "WSL2와 Docker Desktop이 차지한 디스크 공간을 회수" >}}해 보세요. 블로그를 다른 서버로 옮긴다면 {{< post-link "migrate-docker-volumes-ssh" "SSH로 필요한 볼륨만 복사" >}}할 수도 있습니다.

<!--adsense-->

## 옮기기 전에 확인할 것

저는 Windows에서 WSL2 엔진과 Linux 컨테이너를 사용하는 Docker Desktop을 쓰고 있습니다. Docker가 아직 실행 중일 때 PowerShell에서 아래 명령어를 실행합니다.

```powershell
docker context show
docker ps -a --format 'table {{.Names}}\t{{.Status}}'
docker image ls
docker volume ls
Get-PSDrive C,D | Select-Object Name, Free
```

현재 연결된 엔진이 내 컴퓨터의 Docker Desktop인지 확인하세요. 저는 나중에 위로 스크롤해서 이름을 비교할 수 있도록 이 터미널을 열어 둡니다. 애플리케이션에서 직접 확인할 항목도 골라 둡니다. 예를 들면 Ghost에 마지막으로 쓴 글과 그 글에 올린 이미지 같은 것들이요.

Docker Desktop에서 현재 **Disk image location**을 확인합니다. 기본 위치를 쓰고 있다면 아래 명령어로 디스크를 찾을 수 있습니다.

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Filter *.vhdx -Recurse |
    Select-Object FullName, Length
```

대상 드라이브에 디스크를 옮길 공간은 물론 앞으로 용량이 더 늘어날 여유도 있는지 확인하세요. 저는 내장 드라이브에 `D:\DockerData`라는 빈 폴더를 만들어 사용합니다.

### 백업하기

Compose 파일과 바인드 마운트한 폴더를 백업하고 데이터베이스 덤프도 만들어 두세요. 애플리케이션을 정상적으로 중지합니다. Compose 프로젝트라면 Compose 파일이 있는 폴더에서 `docker compose stop`을 실행합니다. 다른 프로젝트도 같은 방법으로 중지하세요.

[Docker Desktop 디스크 전체를 백업](https://docs.docker.com/desktop/settings-and-maintenance/backup-and-restore/)하려면 시스템 트레이에서 Docker Desktop을 완전히 종료하고 WSL에서 작업 중인 내용을 저장한 다음 `wsl --shutdown`을 실행하세요. Docker가 중지된 상태에서 데이터 디스크를 별도의 백업 위치로 복사합니다. 다음 단계에서 선택할 폴더 바깥에 백업을 보관하세요.

## 디스크 옮기기

1. Docker Desktop을 다시 실행하고 톱니바퀴 아이콘을 클릭합니다.
2. **Resources**에서 **Advanced**를 엽니다. 나중에 확인할 수 있도록 현재 위치를 화면 캡처해 둡니다.
3. **Disk image location** 옆의 **Browse**를 누르고 `D:\DockerData`를 선택합니다.
4. 변경 사항을 적용하고 Docker Desktop이 이동을 마친 뒤 다시 시작할 때까지 기다립니다. 작업이 끝나기 전에 컴퓨터가 절전 모드로 들어가지 않도록 하세요.

{{< notice warning >}}Docker가 기존 디스크를 사용할지 교체할지 묻는다면 취소하고 폴더를 확인하세요. 이 예시대로 진행했다면 대상 폴더가 비어 있어야 합니다.{{< /notice >}}

설정이 보이지 않으면 Linux 컨테이너를 사용 중인지 확인하고 **General**에서 WSL2 백엔드를 쓰고 있는지 확인하세요. `docker-desktop-data`의 등록을 해제하라는 예전 가이드를 따라 하기 전에 Docker Desktop 버전도 확인하세요. 설치 환경에 따라 아예 이 배포판이 없는 경우도 있습니다.

<!--adsense-->

## 내 컨테이너는 다 어디로 갔을까?

먼저 **Resources > Advanced**로 돌아가 새 경로를 확인합니다. 그다음 아까 열어 둔 PowerShell 창에서 아래 명령어를 실행합니다.

```powershell
Get-ChildItem 'D:\DockerData' -Recurse -Filter *.vhdx
docker context show
docker ps -a
docker image ls
docker volume ls
```

여기서는 `-a`가 중요합니다. 디스크를 옮기기 전에 컨테이너를 중지해 놓고 `docker ps`만 입력하면 멀쩡하게 옮겨 놓고도 빈 목록만 보고 있을 수 있거든요.

이름이 일치하면 중지했던 프로젝트마다 `docker compose start`를 실행하고 실제 데이터도 확인하세요. Ghost 예시라면 마지막으로 쓴 글을 열어 올려 둔 이미지도 제대로 표시되는지 확인합니다.

볼륨이 보이지 않으면 `docker compose up`을 실행하기 전에 컨텍스트와 디스크 위치를 확인하세요. 그렇지 않으면 찾고 있던 이름과 똑같은 빈 볼륨이 새로 생길 수 있습니다. 이동이 제대로 됐는지 확인할 때까지 백업과 기존 디스크는 그대로 두세요. 원본 디스크를 복구해야 한다면 Docker Desktop을 완전히 종료하고 위에 링크한 백업 가이드의 복원 절차를 따르세요.

<!--adsense-->
