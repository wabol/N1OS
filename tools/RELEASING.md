# Release the n1 maintenance tools

For maintainers of [wabol/N1OS](https://github.com/wabol/N1OS). To update an N1, follow the [English](README.md) or [Chinese](README.zh-CN.md) user guide.

The [tools channel](https://github.com/wabol/N1OS/releases/tag/n1-tools-stable) already exists. It is a mutable GitHub pre-release so the latest normal release remains the bootable image. Keep its tag and asset names stable. The updater uses them as fixed download paths.

## Prepare and test

1. Increment `image/TOOLS_VERSION` for each package change. Use three decimal components without leading zeros. Never reuse a version for different contents.
2. Keep the four scripts compatible with existing Debian 13 ARM64 installations. Changes to the verifier, trusted keys, installer or required system packages need a separate migration or image.
3. From the repository root, run the tests with Docker for Linux ARM64 and the `v0.1.7` Git tag available locally. The build needs Debian package access. The tests use temporary keys and loopback HTTPS with outbound networking disabled.

```sh
docker build --platform linux/arm64 -t n1os-local:tool-tests - <tools/Dockerfile
bash tools/test-update
```

The read-only [tools workflow](../.github/workflows/tools.yml) runs on a matching `tools-vX.Y.Z` tag, manual dispatch or relevant pull requests. The tools tag does not trigger an image release. Confirm the workflow ran against the reviewed commit and download the `n1-tools-unsigned` artifact.

## Compare and sign

Use a clean checkout of the reviewed commit. Set `CI_TAR` to the downloaded archive inside the extracted artifact and `RELEASE_KEY` to the dedicated Ed25519 private key on the signing machine. Keep this key outside the repository, CI and devices. Never reuse personal or host SSH keys.

Build in a directory without a previous archive or signature. Stop on any difference. The archive must contain only `VERSION`, `n1`, `n1-status`, `n1-timezone` and `n1-wifi` in that order.

```sh
python3 tools/pack n1-tools.tar
tar -tf n1-tools.tar
cmp n1-tools.tar "$CI_TAR"
```

After checking the contents and confirming the comparison succeeded, sign and verify the exact archive.

```sh
ssh-keygen -Y sign -f "$RELEASE_KEY" -n n1os-tools-v1 n1-tools.tar
ssh-keygen -Y verify -f image/n1-tools.signers -I n1os-tools \
  -n n1os-tools-v1 -s n1-tools.tar.sig <n1-tools.tar
```

The [OpenSSH signature namespace](https://manpages.debian.org/trixie/openssh-client/ssh-keygen.1.en.html) and identity must match the installed verifier. Only the public key belongs in `image/n1-tools.signers`, as `n1os-tools ssh-ed25519 BASE64_PUBLIC_KEY`. A key change requires a separately trusted installation procedure. Protect the signing key as it authorizes privileged code.

## Publish an approved update

Archive a versioned copy of the signed pair first. The following command replaces the two public assets in the existing channel. Update its release title and notes to match the newly published tools version.

```sh
gh release upload n1-tools-stable --repo wabol/N1OS --clobber n1-tools.tar n1-tools.tar.sig
```

Download both public assets again and compare them with the signed pair. Run `n1 update --check` on a test device and confirm the expected version. A missing asset or a mismatched pair during replacement should fail verification. Retry once both assets are available. Never bypass verification.

## Recovery

The verifier checks the signature before opening the archive. It stages the tools, switches a single symlink and restores the previous generation if the help or version check fails. Keep rescue media for interrupted writes or filesystem damage.

Rollback preserves the highest installed version and its hashes. A device can reinstall that exact version after rollback but rejects older releases and changed contents at that version. This does not establish freshness on a new device or detect a withheld update. To correct a published package, issue a higher version.
