---
layout: post
title: "VDPAU и VAAPI: аппаратное видео с NVIDIA"
description: "Как включить аппаратное декодирование видео на NVIDIA в Arch Linux: vdpauinfo, vainfo, nvdec, настройки mpv, VLC и браузера"
date: 2026-11-29 20:43:21 +0300
permalink: /vdpau-vaapi-nvidia
categories:
  - linux
  - arch linux
  - nvidia
tags:
  - arch-linux
  - nvidia
  - vdpau
  - vaapi
  - video
---
<p>Видео в высоком разрешении нагрузка не только на процессор, но и на графическую карту. Если у вас NVIDIA, декодирование можно переложить на железо и разгрузить центральный процессор. В Arch Linux для этого есть несколько путей: VDPAU, VAAPI и NVDEC. Ниже разобрано, как понять, что работает, и как включить ускорение в проигрывателе и браузере.</p>

<h2>Чем отличаются VDPAU, VAAPI и NVDEC</h2>

<ul>
 <li>VDPAU, собственный интерфейс NVIDIA для аппаратного декодирования и вывода</li>
 <li>VAAPI, универсальный интерфейс Linux, который NVIDIA поддерживает через отдельный драйвер</li>
 <li>NVDEC, блок аппаратного декодирования внутри видеокарты, доступный через ffmpeg и mpv</li>
</ul>

<p>На практике mpv чаще всего используют NVDEC или VAAPI, а браузер ориентируется на VAAPI. VDPAU остаётся запасным вариантом для старых карт и приложений.</p>

<h2>Проверка поддержки</h2>

<pre><code># Что показывает VDPAU
vdpauinfo | head -30

# Что показывает VAAPI
vainfo

# Установка утилит при необходимости
sudo pacman -S libvdpau-va-gl libva-nvidia-driver ffmpeg</code></pre>

<p>Команда <code>vdpauinfo</code> должна вывести список поддерживаемых кодеков. Если команда не найдена, установите пакет <code>libvdpau</code>. Для VAAPI в выводе <code>vainfo</code> нужны профили H264, HEVC или VP9 в зависимости от поколения карты.</p>

<h2>Настройка mpv</h2>

<p>Быстрая проверка с включённым ускорением:</p>

<pre><code># NVDEC на драйвере NVIDIA
mpv --hwdec=nvdec видео.mkv

# VAAPI через универсальный драйвер
mpv --hwdec=vaapi --vo=gpu видео.mkv

# VDPAU для старых карт
mpv --hwdec=vdpau --vo=vdpau видео.mkv</code></pre>

<p>Чтобы не набирать флаги каждый раз, добавьте в <code>~/.config/mpv/mpv.conf</code> строку <code>hwdec=nvdec</code> или <code>hwdec=vaapi</code>. Проверить, действительно ли включилось ускорение, можно через журнал:</p>

<pre><code>mpv --msg-level=vd=v видео.mkv 2&gt;&amp;1 | grep -i hwdec</code></pre>

<h2>Настройка VLC</h2>

<p>Откройте «Инструменты», затем «Настройки», найдите раздел «Ввод и кодеры». В поле «Аппаратное ускорение декодирования» выберите VAAPI или VDPAU. После перезапуска откройте подробный журнал и убедитесь, что используется выбранный способ.</p>

<h2>Аппаратное видео в браузере</h2>

<p>В Chromium и его сборках ускорение включается через флаги запуска:</p>

<pre><code>chromium --enable-features=VaapiVideoDecoder --use-gl=egl</code></pre>

<p>В Firefox на платформе Linux поддержка зависит от сборки и версии. Проверить результат можно на странице <code>about:support</code>, где указано, используется ли аппаратное декодирование.</p>

<h2>Частые ошибки</h2>

<h3>Нет профиля HEVC или AV1</h3>
<p>Поддержка кодеков зависит от поколения карты. Старые модели не умеют AV1 в железе, поэтому браузер и проигрыватель автоматически откатываются на программное декодирование. Это нормально, а не ошибка конфигурации.</p>

<h3>Ошибка создания устройства VDPAU</h3>
<p>Проверьте, загружен ли проприетарный драйвер NVIDIA, и убедитесь, что установлен пакет <code>libvdpau</code>. На Wayland лучше сразу перейти на VAAPI или NVDEC.</p>

<h3>Видео идёт с артефактами</h3>
<p>Попробуйте отключить ускорение и сравнить результат. Если артефакты исчезли, причина в несовместимости драйвера с конкретным кодеком. Обновите драйвер или используйте другой способ декодирования.</p>

<h2>Полезные команды</h2>

<ul>
 <li><code>vdpauinfo</code>, список кодеков через VDPAU</li>
 <li><code>vainfo</code>, список профилей через VAAPI</li>
 <li><code>mpv --hwdec=nvdec</code>, проверка декодирования на NVIDIA</li>
 <li><code>ffmpeg -hwaccel cuda</code>, проверка NVDEC через ffmpeg</li>
</ul>

<h2>Полезные ресурсы</h2>

<ul>
 <li><a href="https://wiki.archlinux.org/title/Hardware_video_acceleration">ArchWiki: Hardware video acceleration</a>, общая настройка ускорения</li>
 <li><a href="https://wiki.archlinux.org/title/NVIDIA">ArchWiki: NVIDIA</a>, драйвер и дополнительные библиотеки</li>
</ul>

<h2>Заключение</h2>

<p>Для большинства задач на NVIDIA подходит NVDEC в mpv или VAAPI в браузере. VDPAU стоит оставить как запасной путь для старых приложений. Проверяйте поддержку через <code>vdpauinfo</code> и <code>vainfo</code>, а включение ускорения через журнал проигрывателя, а не на глаз.</p>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/nvidia-bumblebee-ustarevshaya-schema">Статья про bumblebee</a></small></p>
