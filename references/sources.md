# База источников

Это отправная точка по российскому рынку; ссылки, ID и доступность проверяются при установке и каждом запуске. Выберите подходящие источники, не ограничиваясь списком. Данные о компании не означают, что она подходит пользователю.

## Компании

| Компания | Сайт вакансий | hh.ru (employer_id) |
|---|---|---|
| Яндекс | https://yandex.ru/jobs/vacancies | 1740 |
| Aviasales | https://www.aviasales.ru/about/vacancies | искать по названию |
| Авито | https://career.avito.com/vacancies/ | 84585 |
| 2ГИС | https://job.2gis.ru/vacancies | 64174 |
| Ясно | https://work.yasno.live/ | 4841748 |
| Купер | отдельного публичного карьерного сайта нет, основной источник — hh | 1272486 |
| Самокат (ООО «Умный ритейл») | vacancy.samokat.ru — лендинг массового найма; офисные/IT-роли — hh и Habr Ecom.tech | 2460946 |
| Сравни | https://career.sravni.ru/ | 560786 |
| YCLIENTS | https://yclients.huntflow.io/ | 793926 |
| RWB (Wildberries & Russ) | https://career.rwb.ru/ | 87021 |
| Магнит (Omni) | https://omni.magnit.ru/#vakansii | 3590333; также MAGNIT TECH и Магнит (розница) 49357 |
| Сбер | https://rabota.sber.ru/search/ | 3529 |
| Альфа-Банк | https://job.alfabank.ru/vacancies | 80 |
| Т-Банк | https://www.tbank-online.com/career/it/about/ | 78638 |
| Ozon (Ozon Tech, Ozon Банк) | https://ozon.tech/vacancies/ | 2180 |
| Додо (Dodo Brands) | https://dodoteam.ru/vacancies/ | искать по названию |
| Лучи (страховая, ex BestDoctor) | отдельного карьерного сайта нет (luchi.ru → «Смотреть вакансии»), вакансии на hh и Habr | 2730772 |
| Золотое яблоко | https://job.goldapple.ru/ (ИТ: https://gatechteam.ru/) | 776314 |
| Lamoda | https://job.lamoda.ru/vacancies | 780654 |
| Островок (Ostrovok) | https://career.ostrovok.ru/vacancy/ | 697715 |
| OneTwoTrip | https://team.onetwotrip.com/vacancies | 914908 |
| Туту.ру | https://hr.tutu.ru/vacancies | 5325 |
| Суточно.ру | https://sutochno.ru/rabota (на сайте 1 вакансия, основное на hh) | 1302041 |
| Точка Банк | https://hr.tochka.com/vacancies/ | 2324020 |
| Flowwow (Флаувау) | https://flowwow.huntflow.io/ (на hh работодатель Флаувау, в поиске по «Flowwow» не находится) | 5063336 |
| ВкусВилл | https://vkusvill.ru/job/vacancys/ (офис: /job/office/, ссылки заканчиваются на id вакансии hh) | 816144 |
| Делимобиль | https://career.delimobil.ru/ (кнопка «Смотреть вакансии» ведёт на hh) | 3233751 |
| ВсеИнструменты.ру | отдельного сайта нет, «Работа у нас» ведёт на hh | 208707 |
| Профи.ру | https://profi.ru/vacancies/list/ (весь список на одной странице) | 83639 |
| Циан | https://www.cian.ru/career/vacancies/ (счётчики по департаментам) | 1429999 |
| HeadHunter | отдельного сайта нет, только hh | 1455 |
| МТС (МТС, МТС Банк, МГТС, MWS и др.) | https://job.mts.ru/vacancies (API, выгружается целиком) | 3776, 4496 (МТС Банк), 2537115 (розница) |

## Площадки

hh.ru, Habr Карьера, getmatch.ru, SuperJob, GeekJob, Hirify, ВСЕТИ (vseti.app), Zarplata.ru, Rabota.ru. Проверяйте доступность, назначение и полноту для конкретной роли; дополняйте локальными и отраслевыми площадками.

## Telegram

Публичные каналы: cpo_job, hireproproduct, Forproducts, product_jobs, forchiefs, workfortop, it_vakansii_jobs, Getitrussia, top_management_jobs, rabota_jobs_rukovoditeli, adhunt_cpa_job, top_proit. Большинство связано с продуктом и управлением: для других профессий найдите подходящие каналы и согласуйте включение. Публичные страницы t.me/s/ИМЯ и пагинация ?before=ID доступны не всегда; пост — сигнал, а не гарантия активной вакансии. Проверяйте первоисточник.

## Технические приёмы

Для каждого источника фиксируйте URL, запрос и фильтры, метод доступа, пагинацию, критерий окончания, счётчик или другое доказательство, время и ограничения. Сверяйте полученные уникальные ID с количеством результатов при сопоставимых фильтрах. При достижении предела выдачи делите запрос по дате или другому независимому параметру и удаляйте дубли. Для лент читайте до даты предыдущего успешного обхода с перекрытием. При 403, CAPTCHA, проблемах сертификата или отсутствии доступа фиксируйте причину и не объявляйте ноль. Не отключайте проверку сертификата и не обходите защиту. URL, API и идентификаторы работодателей сверяйте заново.
