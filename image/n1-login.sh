# /etc/profile.d: leave remote commands, file transfers and other accounts alone.
case $- in
    *i*)
        if [ -t 0 ] && [ -t 1 ] && [ "$(id -un)" = n1os ]; then
            if grep -Fqw n1os.source=usb /proc/cmdline; then
                printf '%s\n' 'USB: SSH enabled. Use an isolated network. Run passwd to change the default password.' \
                    'U 盘已开启 SSH。请使用隔离网络，可运行 passwd 修改默认密码。'
            fi
            /usr/local/bin/n1-timezone --first-login || :
        fi
        ;;
esac
