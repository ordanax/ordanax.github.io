---
layout: post
title: "NetworkManager: Secrets were required, but not provided"
description: "Почему NetworkManager не может взять пароль Wi-Fi, как проверить агент секретов, связку ключей и пересоздать профиль без потери настроек"
date: 2026-11-30 12:10:00 +0300
scheduled: true
permalink: /networkmanager-secrets
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - networkmanager
  - wifi
  - keyring
---
<p>Ошибка <code>Secrets were required, but not provided</code> появляется, когда в профиле сети нет пароля, а спросить его не у кого. <code>NetworkManager</code> хранит ключ отдельно от настроек и обращается к агенту секретов. Если агент не запущен или связка ключей заблокирована, подключение обрывается на этом шаге.</p>

<h2>Что означает сообщение</h2>

<p>В профиле остаются тип защиты и имя сети, а сам пароль лежит в хранилище. На графическом столе его выдаёт <code>nm-applet</code>, <code>gnome-shell</code> или <code>plasma-nm</code>. На сервере без графики агента нет, поэтому пароль нужно записать в профиль явно или использовать другой инструмент.</p>

<h2>Проверить профиль и агент</h2>

<pre><code>nmcli connection show
nmcli -s connection show "SSID" | grep -i psk
ps aux | grep -E 'nm-applet|gnome-shell|plasmashell'
journalctl -u NetworkManager -b --no-pager | tail -50</code></pre>

<p>Ключ <code>-s</code> разрешает показать секреты. Если строка <code>psk</code> пустая, пароль не сохранён. Журнал службы показывает, пытался ли <code>NetworkManager</code> запросить секрет и какой агент ответил отказом.</p>

<h2>Задать пароль в профиле</h2>

<pre><code>sudo nmcli connection modify "SSID" wifi-sec.key-mgmt wpa-psk
sudo nmcli connection modify "SSID" wifi-sec.psk "пароль"
sudo nmcli connection up "SSID"</code></pre>

<p>Для <code>WPA3</code> вместо <code>wpa-psk</code> укажите <code>sae</code>. Пароль в такой команде попадёт в историю оболочки, поэтому на общей машине лучше использовать <code>nmcli --ask connection up "SSID"</code>: утилита спросит ключ без эха. После успешного подключения профиль сохранит секрет в доступном хранилище.</p>

<h2>Связка ключей и автозапуск</h2>

<pre><code>systemctl --user status gnome-keyring-daemon
systemctl --user status plasma-kwallet

# Для оконного менеджера без агента
nm-applet --indicator</code></pre>

<p>В <code>i3</code>, <code>sway</code> и других минималистичных сессиях агент секретов часто не стартует автоматически. Добавьте <code>nm-applet</code> в автозапуск или настройте связку ключей. Если хранилище заблокировано, разблокируйте его при входе в систему, иначе <code>NetworkManager</code> снова не получит пароль.</p>

<h2>Пересоздать профиль</h2>

<pre><code>nmcli -s connection show "SSID" &gt; ~/ssid-backup.txt
nmcli connection delete "SSID"
nmcli device wifi connect "SSID" --ask
nmcli connection show --active</code></pre>

<p>Перед удалением сохраните вывод с секретами и статическими адресами: они пропадут вместе с профилем. Новая команда с <code>--ask</code> создаст запись заново и сохранит пароль в доступном агенте. Если сеть корпоративная, может понадобиться отдельный профиль с сертификатом.</p>

<h2>Итог</h2>

<p>Ошибка почти всегда означает отсутствие агента секретов или пустой пароль в профиле. Проверьте <code>nmcli -s connection show</code>, запустите подходящий агент и задайте ключ явно. Для одноразового подключения хватит <code>nmcli --ask</code>, а для постоянного лучше исправить причину, а не повторять ввод пароля.</p>
