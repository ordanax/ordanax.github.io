---
layout: post
title: "Восстановление Arch Linux без интернета: pacman -U и офлайн-кэш"
description: "Как восстанавливать Arch Linux без интернета: кэш pacman, откат пакетов, DKMS и локальные репозитории"
date: 2026-11-29 00:00:00 +0300
permalink: /system-recovery-offline
categories:
  - linux
  - arch linux
  - system
tags:
  - arch-linux
  - pacman
  - offline
  - recovery
  - kernel
---
<p>Ситуация знакомая многим: вы выполнили <code>sudo pacman -Syu</code>, но интернет разорвался на полпути, или вы обновили систему, и теперь какие-то пакеты, особенно модули DKMS вроде NVIDIA, перестают работать. В этом гайде разобрано, как восстанавливать систему в офлайн-режиме, используя только то, что есть у вас на диске.</p>

<h2>Почему может понадобиться офлайн-ремонт</h2>

<p>Частые сценарии:</p>

<ul>
 <li>Обновление прервалось посередине, потеря соединения или тайм-аут</li>
 <li>Интернет исчез на неопределенный срок</li>
 <li>Обновились драйверы, и теперь система не грузится</li>
 <li>Нужно откатить пакет до предыдущей версии, но пакетов в кэше нет</li>
</ul>

<h2>Способ 1: кэш pacman, самый частый случай</h2>

<p>Pacman сохраняет скачанные пакеты в <code>/var/cache/pacman/pkg/</code>. Если кэш не очистили, можно откатить любые пакеты:</p>

<pre><code># Показать содержимое кэша для конкретного пакета
pacman -Qs linux | head -5

# Список всех пакетов в кэше
ls /var/cache/pacman/pkg/ | head -20

# Установить конкретную версию из кэша
pacman -U /var/cache/pacman/pkg/linux-5.15.87-1-x86_64.pkg.tar.zst

# Обновить initramfs после отката ядра
mkinitcpio -P</code></pre>

<h3>Если кэш очистили</h3>

<p>Если pacman очистил кэш (<code>pacman -Sc</code> или настройка <code>CacheSize</code> в <code>/etc/pacman.conf</code>), можно попытаться восстановиться из архива Arch:</p>

<pre><code># Архив старых пакетов
https://archive.archlinux.org/

# Или использовать pacman -Sw для скачивания без установки
pacman -Sw linux-5.15.87-1-x86_64</code></pre>

<h2>Способ 2: откат пакета до рабочей версии</h2>

<p>Если нужно откатить пакет, например драйвер NVIDIA после проблемного обновления:</p>

<pre><code># Установить утилиту downgrade, если её нет
sudo pacman -S downgrade

# Утилита покажет доступные версии для отката
sudo downgrade linux

# Или вручную через pacman -U с путем к старому пакету</code></pre>

<h2>Способ 3: локальный репозиторий pacman для нескольких пакетов</h2>

<p>Если нужно откатить несколько пакетов или поддерживать свою архивную версию:</p>

<pre><code># Создать локальный репозиторий
mkdir -p /var/local_repo
cd /var/cache/pacman/pkg/
# Скопировать нужные старые пакеты
cp linux-5.15.*-1-x86_64.pkg.tar.zst /var/local_repo/
cp nvidia-535.133.01-1-x86_64.pkg.tar.zst /var/local_repo/

# Создать базу данных репозитория
sudo repo-add /var/local_repo/local.db.tar.gz

# Добавить репозиторий в pacman.conf
# /etc/pacman.conf
[local-repo]
Server = file:///var/local_repo

# Обновить из локального репозитория
sudo pacman -Syu --local-repo local-repo</code></pre>

<h2>Частые случаи восстановления</h2>

<h3>Проблема: нет звука после обновления WirePlumber</h3>

<pre><code># Посмотреть старые версии в кэше
pacman -Qs wireplumber

# Вернуть предыдущую версию
pacman -U /var/cache/pacman/pkg/wireplumber-0.4.10-1-x86_64.pkg.tar.zst</code></pre>

<h3>Проблема: не работает NVIDIA после обновления ядра</h3>

<pre><code># Список установленных версий NVIDIA
pacman -Qs nvidia

# Откатить на предыдущую версию, если есть в кэше
pacman -U /var/cache/pacman/pkg/nvidia-535.133.01-1-x86_64.pkg.tar.zst

# Пересобрать модули DKMS для новой версии ядра, при необходимости
sudo dkms install -m nvidia -v 535.133.01 -k $(uname -r)</code></pre>

<h3>Проблема: паника ядра после обновления</h3>

<pre><code># Зайти в GRUB, выбрать старое ядро
# Оно появится автоматически после установки нескольких версий

# Или явно установить конкретную версию
pacman -U /var/cache/pacman/pkg/linux-5.15.85-1-x86_64.pkg.tar.zst

# Создать новое initramfs
mkinitcpio -P</code></pre>

<h2>Создание офлайн-кэша заранее</h2>

<p>Лучше всего уберечься от проблем, создавая кэш заранее:</p>

<pre><code># Не очищать кэш при обновлении
# /etc/pacman.conf
[options]
CacheSize = 20G

# Или вручную сохранить пакеты перед обновлением
sudo pacman -S --cacheonly linux nvidia linux-firmware</code></pre>

<h2>Полезные команды</h2>

<ul>
 <li><code>pacman -Qqe</code>, список явно установленных пакетов</li>
 <li><code>pacman -Qdt</code>, список зависимостей без владельцев</li>
 <li><code>pacman -Qi &lt;пакет&gt;</code>, информация о версии и репозитории</li>
 <li><code>ls /var/cache/pacman/pkg/</code>, список доступных в кэше пакетов</li>
</ul>

<h2>Заключение</h2>

<p>Восстановление Arch Linux без интернета задача решаемая, но требует подготовки заранее. Ключевые правила:</p>

<ol>
 <li>Всегда сохраняйте кэш pacman, настройте <code>CacheSize</code> в конфиге</li>
 <li>Перед крупными обновлениями делайте снапшоты Btrfs или timeshift</li>
 <li>Знайте команды <code>pacman -U</code> и <code>dkms</code> для отката</li>
 <li>Храните архив важных пакетов на отдельном диске</li>
</ol>

<p><small>Эта статья входит в серию по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/snapshot-pred-obnovleniem">Статья про снэпшоты перед обновлением</a></small></p>
