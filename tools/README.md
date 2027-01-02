# n1 tools · 独立更新

N1OS v0.1.8 开发版内置更新器。工具包在 [GitHub 独立通道](https://github.com/wabol/N1OS/releases/tag/n1-tools-stable) 发布。首次接入前，请通过独立可信渠道核对专用 Ed25519 发布公钥指纹。

Release key fingerprint for the first bootstrap, to be verified independently

```text
SHA256:Tjz0VV6fGGFqsH/v9DTl+WcidDdL2YsHU+gxe+V7jtQ
```

## 旧设备接入 · One-time setup

原版 v0.1.7 的四个脚本没有升级入口。取得并独立核验包含正式公钥的 N1OS 源码，在目标系统上确认发布公钥指纹，检查下列步骤后再执行。请勿直接执行远程下载的脚本。

For stock v0.1.7 only, use a trusted local checkout of the bootstrap release. Verify its provenance and the dedicated signing key fingerprint separately before running the installer as root. Never accept a key supplied by the download being verified.

```sh
awk '/^n1os-tools / {print $2, $3}' image/n1-tools.signers | ssh-keygen -lf -
# Install curl if missing. OpenSSH client and CA certificates are also required.
sudo apt install curl
sudo bash image/install-tools --migrate
n1 version
n1 update --check
```

接入会核对 v0.1.7 的原始文件哈希，发现本地修改或路径冲突就停止。原件备份在 `/usr/local/lib/n1-tools/legacy`。升级后的首次回退只能恢复到接入后的工具版本。USB 和 eMMC 分开维护。在 USB 上更新不会改变内置的 eMMC 安装包。

Migration checks the original script hashes and stops on conflicts. It retains the old files under `/usr/local/lib/n1-tools/legacy`. Rollback covers one subsequent tool upgrade. It does not undo migration. Update each boot medium separately.

## Test without a device

Use a checkout with the v0.1.7 tag and Docker capable of running ARM64 containers. Building the test environment needs Debian package access. The tests themselves use loopback HTTPS with outbound networking disabled.

```sh
docker build --platform linux/arm64 -t n1os-local:tool-tests - <tools/Dockerfile
bash tools/test-update
```

## Build and sign

1. Use a dedicated, protected Ed25519 release key held outside the repository, CI and N1. Never reuse a personal or device SSH key. Provision only its public part in `image/n1-tools.signers` as a single line of the form `n1os-tools ssh-ed25519 BASE64_PUBLIC_KEY`. Ship this trust anchor in the verified bootstrap and future images. Replace it separately through a trusted local procedure if the key changes.
2. Increment `image/TOOLS_VERSION` for every package change. Use three decimal components without leading zeros. Keep compatibility with the existing Debian 13 ARM64 dependencies. A new dependency, verifier or installer requires a separate migration or image.
3. Run the tests. The read-only tools workflow builds an unsigned artifact on manual dispatch or a matching `tools-vX.Y.Z` tag. This tag does not trigger the image release job. Build locally from the reviewed revision. Compare the local archive with any CI artifact before publication. Work in a clean directory with no existing tar or signature.

```sh
python3 tools/pack n1-tools.tar
tar -tf n1-tools.tar
ssh-keygen -Y sign -f "$RELEASE_KEY" -n n1os-tools-v1 n1-tools.tar
ssh-keygen -Y verify -f image/n1-tools.signers -I n1os-tools \
  -n n1os-tools-v1 -s n1-tools.tar.sig <n1-tools.tar
```

The [OpenSSH signature namespace](https://manpages.debian.org/trixie/openssh-client/ssh-keygen.1.en.html) is fixed. The signature covers the version and all four scripts in one archive. Anyone with signing authority can distribute privileged code. Keep the private key offline.

## Publish after release approval

Use a separate mutable GitHub [pre-release](https://cli.github.com/manual/gh_release_create) named `n1-tools-stable` to keep the image as the latest normal release. Create the channel once at the reviewed commit. For subsequent updates upload the two new files together. Keep the signed versioned copies separately. An immutable release cannot serve this mutable channel.

```sh
# First publication only
gh release create n1-tools-stable --repo wabol/N1OS --target "$REVIEWED_COMMIT" \
  --prerelease --latest=false --title 'n1 tools' --notes 'Signed n1 tool updates' \
  n1-tools.tar n1-tools.tar.sig

# Subsequent publications only
gh release upload n1-tools-stable --repo wabol/N1OS --clobber n1-tools.tar n1-tools.tar.sig
```

After publishing, use `n1 update --check` on a test installation. A missing asset or mismatched pair during replacement fails verification. Retry after both assets are available. Never bypass verification. To repair a release, issue a higher version.

## Recovery

The local verifier checks the signature before opening the archive. It switches a single symlink after staging and keeps one verified previous copy. The highest installed version and its hashes survive rollback. This prevents replay below the known version but cannot establish freshness on a new device or detect a withheld update. A failed help/version check restores the previous generation. If the menu cannot start, run `sudo /usr/local/lib/n1-update rollback` at a terminal and type `ROLLBACK`. Keep rescue media for power loss or filesystem damage.
