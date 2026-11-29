---
layout: post
title: "Восстановление системы Arch Linux без интернета: pacman -U и офлайн-кэш"
description: "Как восстанавливать систему Arch Linux когда нет интернета: использование кэша pacman, downgrade пакетов, работы с DKMS и локальные репозитории"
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
<p>Ситуация знакомая многим: вы выполнили <code>sudo pacman -Syu</code>, но интернет разорвался на полпути, или вы обновили систему, и теперь какие-то пакеты (особенно DKMS-модули вроде NVIDIA) перестают работать. В этом гайде мы разберем, как восстанавливать систему в офлайн-режиме, используя только то, что есть у вас на диске.</p>

<h2>Почему может понадобиться офлайн-ремонт</h2>

<p>Частые сценарии:</p>

<ul>
 <li>Обновление прервалось посередине (потеря соединения, тайм-аут)</li>
 <li>Интернет исчез на неопределенный срок</li>
 <li>Обновились драйверы, и теперь система не грузится</li>
 <li>Нужно откатить пакет до предыдущей версии, но пакетов в кэше нет</li>
</ul>

<h2>Способ 1: Использование кэша pacman (самый частый случай)</h2>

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

<p>ЕслиPacman очистил кэш (<code>pacman -Sc</code> или настройка <code>CacheSize</code> в <code>/etc/pacman.conf</code>), можно попытаться восстановить из архива Arch:</</p>

<pre><code># Архив старых пакетов
https://archive.archlinux.org/

# Или использовать pacman -Sw для скачивания без установки
pacman -Sw linux-5.15.87-1-x86_64</code></pre>

<h2>Способ 2: Downgrade пакета доKnown-Working версии</h2>

<p>Если нужно откатить пакет (например, NVIDIA-драйвер после проблемного обновления):</p>

<pre><code># Установить downgrade (если нет)
sudo pacman -S downgrade

# Downgrade покажет доступные версии для отката
sudo downgrade linux

# Или вручную через pacman -U с путем к старому пакету</code></pre>

<h2>Способ 3: Локальный репозиторий pacman (для нескольких пакетов)</h2>

<p>Если нужно откатить несколько пакетов или поддерживать свою "архивную" версию:</p>

<pre><code># Создать локальный репозиторий
mkdir -p /var/local_repo
cd /var/cache/pacman/pkg/
# Скопировать нужные старые пакеты
cp linux-5.15.*-1-x86_64.pkg.tar.zst /var/local_repo/
cp nvidia-535xx-535.133.01-1-x86_64.pkg.tar.zst /var/local_repo/

# Создать базу данных репозитория
sudo repo-add /var/local_repo/local.db.tar.gz

# Добавить репозиторий в pacman.conf
# /etc/pacman.conf
[local-repo]
Server = file:///var/local_repo

# Обновить из локального репо
sudo pacman -Syu --local-repo local-repo</code></pre>

<h2>Частые случаи восстановления</h2>

<h3>Проблема: Нет звука после обновления WirePlumber</h3>

<pre><code># Посмотреть старые версии в кэше
pacman -Qs wireplumber

# Вернуть предыдущую версию
pacman -U /var/cache/pacman/pkg/wireplumber-0.4.10-1-x86_64.pkg.tar.zst</code></pre>

<h3>Проблема: Не работает NVIDIA после обновления ядра</h3>

<pre><code># Список установленных версий NVIDIA
pacman -Qs nvidia

# Откатить на предыдущую версию (если есть в кэше)
pacman -U /var/cache/pacman/pkg/nvidia-535xx-535.133.01-1-x86_64.pkg.tar.zst

# Пересобрать DKMS-модули для новой версии ядра (при необходимости)
sudo dkms install -m nvidia -v 535.133.01 -k $(uname -r)</code></pre>

<h3>Проблема: Kernel panic после обновления</h3>

<pre><code># Зайти в GRUB, выбрать старое ядро
# Оно появится автоматически после установки нескольких версий

# Или явно установить конкретную версию
pacman -U /var/cache/pacman/pkg/linux-5.15.85-1-x86_64.pkg.tar.zst

# Создать новое initramfs
mkinitcpio -P</code></pre>

<h2>Создание офлайн-кэша заранее</h2>

<p>Лучше всего предотвра проблемы, создавая кэш заранее:</p>

<pre><code# Не очищать кэш при обновлении
# /etc/pacman.conf
[options]
CacheSize = 20G  # Сохранять до 20ГБ пакетов в кэше

# Или ручно сохранить пакеты перед known update
sudo pacman -S --cacheonly linux nvidia linux-firmware</code></pre>

<h2>Полезные команды</h2>

<ul>
 <li><code>pacman -Qqe</code> — список явно установленных пакетов</li>
 <li><code>pacman -Qdt</code> — список зависимостей (orphan packages)</li>
 <li><code>pacman -Qi <package></code> — информация о версии и репозитории</li>
 <li><code>ls /var/cache/pacman/pkg/</code> — список доступных в кэше пакетов</li>
</ul>

<h2>Заключение</h2>

<p>Восстановление системы Arch Linux без интернета — задача решаемая, но требует заранее подготовки. Ключевые правила:</p>

<ol>
 <li>Всегда сохраняйте кэш pacman (настройте <code>CacheSize</code> в конфиге)</li>
 <li>Перед крупными обновлениями делайте снапшоты Btrfs/<code>timeshift</code></li>
 <li>Знайте команды <code>pacman -U</code> и <code>dkms</code> для отката</li>
 <li>Храните архив важных пакетов на отдельном диске</li>
</ol>

<p><small>Эта статья является частью серии по содержанию контент-плана блога «Все об Arch Linux». Ссылка на партию: <a href="https://ordanax.github.io/2026-11-29-snapshot-pred-obnovleniem.md">Статья про снэпшоты перед обновлением</a></small></p>
