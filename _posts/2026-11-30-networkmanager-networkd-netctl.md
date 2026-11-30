---
layout: post
title: "NetworkManager, systemd-networkd и netctl: что выбрать"
description: "Разница между тремя менеджерами сети, когда достаточно systemd-networkd, зачем нужен NetworkManager и как перейти без потери доступа"
date: 2026-11-30 12:15:00 +0300
scheduled: true
permalink: /networkmanager-networkd-netctl
categories:
  - linux
  - arch linux
  - network
tags:
  - arch-linux
  - networkmanager
  - systemd
  - network
---
<p>В <code>Arch Linux</code> сеть можно настроить тремя способами, и они плохо уживаются на одном интерфейсе. <code>NetworkManager</code> удобен на ноутбуке, <code>systemd-networkd</code> уже входит в систему и хорошо подходит серверу, а <code>netctl</code> остался в старых инструкциях. Ниже сравнение и порядок перехода.</p>

<h2>Коротко о каждом</h2>

<ul>
  <li><code>NetworkManager</code> управляет проводными и беспроводными подключениями, хранит пароли, умеет <code>VPN</code> и имеет консольный клиент <code>nmcli</code>.</li>
  <li><code>systemd-networkd</code> настраивает адреса, маршруты, мосты и <code>VLAN</code> по файлам. Для <code>Wi-Fi</code> ему нужен отдельный клиент, например <code>iwd</code> или <code>wpa_supplicant</code>.</li>
  <li><code>netctl</code> использует профили в каталоге <code>/etc/netctl</code>. Проект устарел, в новых установках его обычно нет, и переносить на него смысла мало.</li>
</ul>

<h2>Когда что выбрать</h2>

<p>Ноутбук с <code>Wi-Fi</code>, гостиничными сетями и переключением между ними: <code>NetworkManager</code>. Сервер с одним проводным интерфейсом и статическим адресом: <code>systemd-networkd</code>. Виртуальная машина или контейнер с простой сетью: тоже <code>systemd-networkd</code>. Если в инструкции предлагают <code>netctl</code>, лучше сразу переписать шаги под один из двух современных вариантов.</p>

<h2>Проверить, что запущено</h2>

<pre><code>systemctl status NetworkManager
systemctl status systemd-networkd
systemctl status systemd-resolved
ip -br addr
nmcli device status</code></pre>

<p>На каждом интерфейсе должен работать только один менеджер. Если <code>NetworkManager</code> и <code>systemd-networkd</code> включены одновременно, адрес может появляться и исчезать, а маршрут по умолчанию будет меняться непредсказуемо. Проверьте состояние служб перед изменениями.</p>

<h2>Переход на <code>NetworkManager</code></h2>

<pre><code>sudo systemctl disable --now systemd-networkd
sudo systemctl disable --now systemd-resolved
sudo systemctl enable --now NetworkManager
nmcli device status</code></pre>

<p>Сначала отключите старый менеджер, затем включите новый. Если <code>systemd-resolved</code> нужен для <code>DNS</code>, его можно оставить, но <code>NetworkManager</code> должен быть настроен на работу с ним. Проверьте, что после перезагрузки адрес выдаётся, а не остаётся от прошлой сессии.</p>

<h2>Переход на <code>systemd-networkd</code></h2>

<pre><code>sudo systemctl disable --now NetworkManager
sudo systemctl enable --now systemd-networkd
sudo systemctl enable --now systemd-resolved
networkctl status</code></pre>

<p>Одной службы мало: нужен файл <code>.network</code> с настройками интерфейса. Без него <code>systemd-networkd</code> запустится, но адрес не назначит. Пример такого файла разобран в статье про статический адрес. После включения проверьте <code>networkctl status</code> и таблицу маршрутов.</p>

<h2>Итог</h2>

<p>Для дома и ноутбука берите <code>NetworkManager</code>, для сервера хватит <code>systemd-networkd</code>. <code>netctl</code> считайте устаревшим и не смешивайте с другими менеджерами. Главное правило: один интерфейс, один управляющий процесс, иначе диагностика превращается в угадывание.</p>
