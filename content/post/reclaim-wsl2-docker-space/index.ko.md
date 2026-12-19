+++
author = "Lonus"
title = "WSL2와 Docker Desktop이 차지한 디스크 공간 되찾기"
date = "2026-12-18"
draft = false
description = "가상 디스크별 사용량을 확인하고 Docker 빌드 캐시를 정리한 뒤 Windows에서 WSL2 가상 디스크 파일 크기를 줄이는 방법입니다."
tags = ["wsl2","docker","windows","linux"]
categories = ["Guide","Windows","Docker"]
image = "reclaim-wsl2-docker-space.png"
+++
<!--adsense-->

> **요약** 먼저 `docker system df -v`를 실행하세요. 파일을 지웠는데도 Windows의 여유 공간이 그대로라면 가상 디스크를 압축하기 전에 파일이 어느 디스크에 있었는지부터 확인하세요.

## 내 디스크 공간은 다 어디로 갔을까?

Debian 홈 디렉터리에 20GB짜리 파일이 하나 있다고 해볼게요. 파일을 지우고 `df -h /`를 실행하니 예상대로 20GB가 돌아왔습니다. 그런데 **내 PC**를 열고 새로 고침을 해도 C 드라이브는 여전히 꽉 차 있습니다.

같은 파일을 `/mnt/c/Users`에서 지웠다면 아마 이 글을 쓸 일도 없었을 겁니다.

`/mnt/c` 아래의 파일은 Windows 드라이브에 직접 저장됩니다. 반면 제 Debian 홈 디렉터리는 `ext4.vhdx`라는 가상 디스크 파일 안에 있습니다. Debian에 파일을 추가하면 이 가상 디스크 파일도 커지는데, 파일을 지워도 커진 크기가 그대로 유지될 수 있습니다. 게다가 Docker Desktop은 따로 쓰는 디스크가 하나 더 있어요.

## 어떤 디스크를 확인해야 할까?

평소 쓰는 Windows 계정으로 PowerShell을 관리자 권한으로 엽니다. 나중에 경로를 그대로 쓸 수 있게 이 창은 열어 둡니다. 우선 Windows의 여유 공간과 Docker의 사용량을 확인합니다.

```powershell
Get-PSDrive C | Select-Object Name, Free
wsl --list --verbose
docker system df -v
docker ps -a
docker volume ls
```

Debian 디스크는 [Microsoft에서 안내하는 레지스트리 조회 방법](https://learn.microsoft.com/en-us/windows/wsl/disk-space#how-to-locate-the-vhdx-file-and-disk-path-for-your-linux-distribution)으로 찾습니다. `Debian`을 앞에서 확인한 배포판 이름으로 바꾸세요.

```powershell
$distro = Get-ChildItem 'HKCU:\Software\Microsoft\Windows\CurrentVersion\Lxss' |
    Where-Object { $_.GetValue('DistributionName') -eq 'Debian' }
$disk = Join-Path $distro.GetValue('BasePath') 'ext4.vhdx'
Get-Item -LiteralPath $disk | Select-Object FullName, Length
```

Docker Desktop은 아래 경로부터 확인합니다.

```powershell
Get-ChildItem "$env:LOCALAPPDATA\Docker\wsl" -Recurse -Filter *.vhdx |
    Select-Object FullName, Length
```

예전에 적어 둔 경로는 `data\ext4.vhdx`였고 나중에 적은 경로는 `disk\docker_data.vhdx`였습니다. 이미 Docker 데이터를 옮겼다면 **Settings > Resources > Advanced**에서 실제 위치를 확인하세요. 확장자가 `.vhdx`라고 해서 처음 보이는 파일을 고르면 안 됩니다.

여기까지 따라왔다면 `$disk`는 Debian 디스크를 가리킵니다. Docker 디스크를 작업하려면 방금 확인한 데이터 파일 경로로 `$disk`를 바꾸세요. 아래는 최근 설치한 환경에서 볼 수 있는 기본 경로의 예입니다.

```powershell
# Only for Docker Desktop if this matches your data disk
$disk = "$env:LOCALAPPDATA\Docker\wsl\disk\docker_data.vhdx"
```

```powershell
Get-Item -LiteralPath $disk | Select-Object FullName, Length
```

명령어가 실패하면 여기서 멈추고 경로를 확인하세요. 파일 탐색기에서 해당 파일을 마우스 오른쪽 버튼으로 클릭하고 **속성**을 열어 **디스크 할당 크기**를 적어 둡니다. 스파스 파일이라면 이 숫자가 PowerShell에 표시된 파일 길이와 꽤 다를 수 있어요.

<!--adsense-->

## Docker 정리하기

`docker system df`에서 **Build Cache**가 공간을 가장 많이 차지한다면 저는 여기서부터 시작합니다.

```powershell
docker builder prune --filter "until=168h"
docker system df
```

일주일이 넘은 빌드 캐시 중 참조가 끊겨 정리할 수 있는 항목을 지우기 전에 확인을 요청합니다. 다음에 이미지를 빌드할 때는 Docker가 해당 단계를 다시 실행하느라 시간이 더 걸릴 수 있어요.

{{< notice warning >}}볼륨을 쓰던 컨테이너를 삭제했다는 이유만으로 볼륨이 미사용 상태로 표시될 수 있습니다. 그 안에 데이터베이스 전체가 남아 있을 수도 있어요. 내용물을 확인하고 백업을 마치기 전에는 볼륨을 지우지 마세요.{{< /notice >}}

Docker Desktop이 공간을 회수할 시간을 조금 준 다음 Windows에서 다시 확인합니다. 실제로 쓰는 이미지와 볼륨이 공간을 차지하고 있다면 저는 {{< post-link "move-docker-desktop-data" "Docker Desktop 데이터를 다른 드라이브로 옮기는 방법" >}}을 택하겠습니다.

## 가상 디스크 파일 크기 줄이기

Docker 디스크를 선택했다면 다음 코드 블록은 건너뛰고 WSL 종료 단계로 넘어가세요. Debian이라면 먼저 Linux에서 어떤 블록이 비어 있는지 가상 디스크에 알려 줍니다.

```powershell
wsl -d Debian -- df -h /
wsl -d Debian -u root -- fstrim -v /
```

이 명령어는 **Debian**의 루트 파일 시스템에만 TRIM을 실행합니다. Docker Desktop이 따로 쓰는 디스크에는 적용되지 않습니다. `fstrim`이 출력한 숫자만큼 Windows의 여유 공간이 늘어난다는 보장도 없습니다.

### WSL 종료하기

Compose 프로젝트마다 해당 폴더에서 `docker compose stop`을 실행합니다. 따로 실행한 컨테이너는 `docker ps`로 이름을 확인한 다음 `docker stop my-container`에서 `my-container`를 해당 이름으로 바꿔 실행합니다.

{{< notice warning >}}작업 내용을 저장하고 컨테이너를 정상적으로 중지한 다음 시스템 트레이에서 Docker Desktop을 종료하세요. 다음 명령어는 실행 중인 WSL 배포판을 모두 종료합니다. 작업할 가상 디스크가 오프라인일 때 백업을 만들어 다른 드라이브에 보관하세요.{{< /notice >}}

아까 열어 둔 PowerShell 창에서 다음 명령어를 실행합니다.

```powershell
wsl --shutdown
wsl --list --running
```

WSL에 연결된 VS Code 창처럼 WSL을 다시 시작할 수 있는 프로그램도 닫습니다. 실행 중인 배포판 목록이 비면 디스크를 백업 드라이브에 복사합니다. `E:\Backups`를 여유 공간이 충분한 다른 드라이브에 있는 기존 폴더로 바꾸세요. Docker Desktop은 계속 종료해 둡니다.

```powershell
$backup = Join-Path 'E:\Backups' ("{0}-{1}.vhdx" -f (Get-Item -LiteralPath $disk).BaseName, (Get-Date -Format 'yyyyMMdd-HHmmss'))
Copy-Item -LiteralPath $disk -Destination $backup -ErrorAction Stop
Get-Item -LiteralPath $disk, $backup | Select-Object FullName, Length
```

복사가 끝나고 두 파일의 크기가 같은지 확인한 뒤 진행하세요. 다음 명령어는 DiskPart에서 **원본** 디스크를 선택할 때 쓸 한 줄을 출력합니다. 출력된 줄을 복사한 다음 DiskPart를 실행하세요.

```powershell
'select vdisk file="{0}"' -f $disk
diskpart
```

`DISKPART>` 프롬프트에 복사한 줄을 붙여 넣고 실행한 다음 `detail vdisk`를 실행합니다. Debian 디스크가 D 드라이브에 있다면 이런 식입니다.

```text
select vdisk file="D:\WSL\Debian\ext4.vhdx"
detail vdisk
```

경로를 다시 한번 확인하세요. [동적 확장 방식의 가상 디스크는 분리된 상태에서 DiskPart로 크기를 줄일 수 있습니다](https://learn.microsoft.com/en-us/windows-server/administration/windows-commands/compact-vdisk). 사용 중이거나 디스크 유형이 다르거나 어떤 디스크를 선택했는지 확신이 없다면 `exit`를 입력하고 여기서 멈추세요.

```text
compact vdisk
exit
```

백업을 마치고 분리한 Docker 데이터 디스크에도 같은 DiskPart 조건이 적용됩니다. Docker가 관리하는 디스크가 사용 중이거나 지원되지 않는다고 나오면 그대로 두세요. 강제로 분리하거나 스파스 설정을 바꾸지 마세요.

## 공간이 돌아왔을까?

**디스크 할당 크기**를 다시 확인하고 여유 공간을 처음 적어 둔 숫자와 비교합니다. 아래는 C 드라이브와 제 Debian 환경을 확인하는 명령어입니다.

```powershell
Get-PSDrive C | Select-Object Name, Free
wsl -d Debian -- df -h /
```

디스크가 D 드라이브에 있다면 작업 전후 모두 `Get-PSDrive D`를 쓰세요. Docker의 경우 시작 메뉴에서 Docker Desktop을 열고 엔진이 시작되면 `docker ps -a`와 `docker volume ls`를 실행하세요. 앞에서 중지한 프로젝트 폴더마다 `docker compose start`를 실행하고 데이터가 그대로인지 확인합니다.

`df -h /` 결과가 가상 디스크 크기를 줄이기 직전과 똑같아도 괜찮습니다. 제가 줄이려던 건 이 파일이 **Windows에서** 차지하는 공간이었으니까요.

<!--adsense-->
