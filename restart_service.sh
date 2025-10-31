pwd
echo "user:"
echo $USER
export
#/usr/bin/dbus-run-session /usr/bin/systemctl --user restart ff_party.service
kill -9 `ps aux | grep 'python http_server.py' | grep -v 'grep' | awk '{print $2}'`
