+++
author = "Lonus"
title = "WSL2에 외장 EXT4 드라이브 마운트하기"
slug = "mounting-external-ext4-drive-to-wsl2"
date = "2023-09-21T03:19:12-04:00"
description = "Ubuntu가 설치된 드라이브의 ext4 파티션을 WSL2에 마운트해 Windows에서 파일에 접근하는 방법입니다."
tags = ["linux", "ubuntu", "wsl2", "windows"]
categories = ["linux", "ubuntu", "wsl2", "windows"]
aliases = ["wsl2-mounting-drive"]
image = "assets/images/EXT4WSL.png"
+++
<!--adsense-->

> **요약** Linux가 설치된 파티션을 이미 알고 있다면 PowerShell에서 아래 명령어로 드라이브의 DeviceID부터 확인하세요.

```
GET-CimInstance -query "SELECT * from Win32_DiskDrive"
```

아래 명령어에서 PHYSICALDRIVE1을 본인 드라이브 이름으로, 파티션 번호를 실제 Linux 파티션 번호로 바꿔 실행하세요.

```
wsl --mount \\\\.\PHYSICALDRIVE1 --partition 2 --type ext4
```
마운트가 끝나면 WSL에서 아래 경로로 이동합니다.
```
/mnt/wsl/PHYSICALDRIVE1p2 # PHYSICALDRIVE 번호는 본인 드라이브에 맞추세요. p2는 두 번째 파티션입니다.
```
## 왜 이 작업이 필요했을까? {#reason-why}
저는 코딩을 하거나 Docker로 이것저것 실험할 때 듀얼 부팅 환경을 즐겨 씁니다. 보통 Windows와 Ubuntu를 서로 다른 드라이브에 설치해 두는데요. Windows에서 작업하다 보면 참고하고 싶은 파일이나 예전에 쓰던 컨테이너가 Ubuntu 쪽에 있다는 게 뒤늦게 생각날 때가 있습니다. 파일 하나 보자고 작업을 멈추고 Ubuntu로 재부팅한 다음 저장소에 커밋하거나 외장 드라이브로 복사해서 다시 돌아오려니 여간 번거로운 게 아니더군요.

> 처음부터 외장 드라이브에 파일을 두고 양쪽에서 쓰면 되지 않느냐고요? 제 환경에서는 WSL2에서 외장 드라이브나 Windows가 설치된 드라이브의 파일을 읽고 쓰는 속도가 그리 만족스럽지 않았습니다.

그래서 재부팅하는 대신 Ubuntu가 설치된 드라이브를 WSL2에 직접 마운트해 보기로 했습니다.

{{< notice warning >}}저는 두 운영체제를 서로 다른 드라이브에 설치한 환경에서 진행했습니다. 한 드라이브에 두 운영체제를 설치한 경우에도 이 방법이 통하는지는 확인하지 못했습니다.{{< /notice >}}

<!--adsense-->

## 드라이브의 DeviceID 확인하기 {#getting-the-deviceid-of-the-drive}

Windows에서 PowerShell을 관리자 권한으로 열고 아래 명령어를 실행하면 마운트할 드라이브의 DeviceID를 확인할 수 있습니다.

```powershell
GET-CimInstance -query "SELECT * from Win32_DiskDrive"
```
### 쿼리 뜯어보기 {#know-the-query}
이 PowerShell 명령어는 CIM(Common Information Model) cmdlet을 사용해 Windows에 연결된 디스크 드라이브 정보를 가져옵니다.
#### 각 부분의 역할 {#query-breakdown}

**GET-CimInstance**
- CIM 클래스에서 정보를 가져오는 PowerShell cmdlet입니다. CIM은 컴퓨터와 장치의 관리 정보를 일정한 형식으로 표현하는 표준입니다. 디스크 드라이브 같은 하드웨어 정보도 이 방식으로 조회할 수 있습니다.

**-query**
- 조회할 CIM 인스턴스를 쿼리로 지정하는 매개변수입니다.

**SELECT * from Win32_DiskDrive**
큰따옴표 안에 들어 있는 실제 쿼리입니다. 두 부분으로 나눠 볼게요.

**SELECT**
- SQL과 비슷하게 가져올 속성이나 열을 지정합니다. 여기서는 `*`를 와일드카드로 사용해 Win32_DiskDrive 클래스의 각 인스턴스에서 모든 속성을 가져옵니다.

**from Win32_DiskDrive**
- 어떤 CIM 클래스를 조회할지 지정합니다. Win32_DiskDrive는 Windows 시스템의 물리 디스크 드라이브를 나타냅니다. 제조사, 모델, 용량 등 드라이브에 관한 여러 속성이 들어 있습니다.

이 쿼리와 함께 GET-CimInstance를 실행하면 PowerShell이 WMI(Windows Management Instrumentation)를 통해 Win32_DiskDrive 클래스를 조회합니다. 그러면 연결된 드라이브별로 사용 가능한 정보가 PowerShell 콘솔에 표시됩니다.

드라이브 이름, 제조사, 모델, 인터페이스 종류(SATA, NVMe 등), 용량 등을 확인할 수 있습니다. 시스템 관리자가 하드웨어 상태를 살펴보거나 문제를 진단하고 장비 목록을 정리할 때도 쓰는 명령어입니다.


![PowerShell에서 확인한 드라이브 목록과 DeviceID](assets/images/deviceID.png)

제 PC에 연결된 드라이브 목록입니다. Ubuntu가 설치된 드라이브의 모델명은 **APPLE HDD HTS541010A9E662**이고 이 드라이브의 **DeviceID**는 `\\.\PHYSICALDRIVE1`입니다.

{{< notice note >}}DeviceID를 복사할 때는 역슬래시(`\`)도 하나도 빠뜨리지 말고 복사하세요.{{< /notice >}}

<!--adsense-->

## WSL2에 드라이브 마운트하기 {#mounting-the-drive-to-wsl2}
마운트할 드라이브의 `DeviceID`를 확인했으니 같은 PowerShell 창에서 아래 명령어를 실행합니다.

```powershell
wsl --mount \\.\PHYSICALDRIVE1
```
여기서는 파티션을 지정하지 않고 드라이브 전체를 마운트하려고 했습니다. 제 경우 첫 번째 파티션이 EFI 파티션이라 아래 오류가 났습니다. WSL에서 `dmesg`로 자세한 내용을 확인할 수 있습니다.
```
The disk was attached but failed to mount: Invalid argument.
For more details, run 'dmesg' inside WSL2.
```
![드라이브를 마운트했을 때 나온 오류](assets/images/mountDrive.png)

새 터미널에서 WSL을 열고 방금 출력된 안내에 따라 `dmesg`를 입력해 오류를 확인합니다.

![dmesg에 기록된 마운트 오류](assets/images/dmesg.png)

드라이브 자체는 WSL에 연결됐지만 Ubuntu의 EFI 파티션인 첫 번째 파티션을 마운트하는 과정에서 `failed 22`가 나왔습니다. 제 드라이브가 `/dev/sdf`로 잡힌 것도 보입니다. `lsblk`로 다시 확인해 볼게요.

![lsblk로 확인한 디스크와 파티션](assets/images/lbslk.png)

`lsblk`의 출력에서 `sdf`는 드라이브 전체, `sdf1`은 EFI 파티션, `sdf2`는 Ubuntu가 설치된 파티션입니다.

<!--adsense-->

## ext4 파티션 마운트하기 {#mounting-the-ext4-partition}

`lsblk`를 실행하니 제 드라이브에는 파티션이 두 개 있었습니다. Ubuntu를 설치할 때 파일 시스템을 따로 바꾸지 않았다면 보통 `ext4`를 쓰고 있을 겁니다. 다른 형식으로 포맷했다면 다음 명령어도 그에 맞게 수정하세요.

제 경우에는 `sdf2`, 즉 두 번째 파티션이 `ext4`로 포맷돼 있으니 PowerShell에서 이렇게 실행합니다.

```powershell
wsl --mount \\.\PHYSICALDRIVE1 --partition 2 --type ext4
```


![두 번째 파티션을 마운트한 결과](assets/images/mountPartition.png)

<!--adsense-->

## 마운트한 파티션 열기 {#accessing-the-partition}
마운트가 끝나면 WSL에서 아래 경로로 접근할 수 있습니다.
```bash
/mnt/wsl/PHYSICALDRIVE1p2 # PHYSICALDRIVE 번호는 본인 드라이브에 맞추세요. p2는 두 번째 파티션입니다.
```
이제 파일 하나 보려고 컴퓨터를 재부팅하지 않아도 Ubuntu에 있는 파일을 열 수 있습니다.

이렇게 드라이브를 연결해 두면 WSL2에서 바로 {{< post-link "backup-linux-permissions" "권한과 소유권을 유지한 채 Ubuntu 폴더를 백업" >}}할 수도 있습니다.

<!--adsense-->
