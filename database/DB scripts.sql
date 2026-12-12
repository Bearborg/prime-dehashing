--This file contains a variety of SQL snippets that I've found useful when querying the resource db.


-- Display match stats
with const as (select 'MP1/1.00' as game, null as pak),
meta as (
	select count(distinct(hash)) as total_assets from const, asset_usages us
	where us.game = const.game
	and iif(const.pak is not null, us.pak = const.pak COLLATE NOCASE, 1)
),
match_groups as (
	select au.type, ap.path_matches as matches, count(distinct au.hash) as hits
	from const, asset_paths ap
	inner join asset_usages au on ap.hash = au.hash
	where au.game = const.game
	and iif(const.pak is not null, au.pak = const.pak COLLATE NOCASE, 1)
	group by au.type, ap.path_matches
)
select coalesce(unmatched.type, matched.type) as type,
coalesce(matched.hits, 0) as matched,
coalesce(matched.hits, 0) + coalesce(unmatched.hits, 0) as all_assets,
round((100.00 * coalesce(matched.hits, 0)) / max((coalesce(matched.hits, 0) + coalesce(unmatched.hits, 0)), 1), 2) as pct_matched
,round(100.00 * (coalesce(matched.hits, 0) + coalesce(unmatched.hits, 0)) / meta.total_assets, 2) as pct_of_total
from (
	select 2 as order_num, type, hits from match_groups where matches = 0
	union all
	select 1 as order_num, 'Total' as type, sum(hits) as hits from match_groups where matches = 0
) as unmatched
full outer join (
	select 2 as order_num, type, hits from match_groups where matches = 1
	union all
	select 1 as order_num, 'Total' as type, sum(hits) as hits from match_groups where matches = 1
) as matched on matched.type = unmatched.type
, meta
order by coalesce(unmatched.order_num, matched.order_num), coalesce(unmatched.type, matched.type)

--Missing files
select ar.game, ar.source, us.type, ar.target from asset_references ar
left join assets on ar.target = assets.hash
inner join asset_usages us on ar.source = us.hash and us.game = ar.game
where assets.hash is NULL
group by ar.target, us.game
order by ar.game, us.type, target

--fetch all deps
select ap2.path || IIF(ap2.path_matches, '', '!!') as path, ap2.hash, us.type
from asset_paths ap
inner join asset_references ar on ar.source = ap.hash
inner join asset_usages us on us.hash = ar.target
inner join asset_paths ap2 on ap2.hash = ar.target
where ap.hash = '4bff15fc' COLLATE NOCASE
--and us.game = 'MP1/1.00'
group by ap2.hash
order by us.type, ap2.path

--fetch all deps recursively WIP
WITH RECURSIVE deps_recursive(hash, path, path_matches, rel_path) AS (
    SELECT *, '' as rel_path from asset_paths where hash = '1A666C55' COLLATE NOCASE

    UNION ALL

    SELECT ap.*, rel_path || '/' || printf('%05d', ar.rowid) as rel_path from asset_paths ap
	inner join asset_references ar ON ar.target = ap.hash
	join deps_recursive dr on ar.source = dr.hash
)
SELECT * FROM deps_recursive order by rel_path;

--fetch all refs
select ap2.path || IIF(ap2.path_matches, '', '!!') as path, ap2.hash, us.type
from asset_paths ap
inner join asset_references ar on ar.target = ap.hash
inner join asset_usages us on us.hash = ar.source
inner join asset_paths ap2 on ap2.hash = ar.source
where ap.hash = '2c56d2d4' COLLATE NOCASE
--and us.game = 'MP2/NTSC'
group by ap2.hash
order by us.type, ap2.path

--MPR only models
select us.* from asset_usages us
left join asset_usages us2 on us2.hash = us.hash and us2.game <> 'MPR'
where us.game = 'MPR'
and us.type = 'CMDL'
and us2.hash is null
order by us.pak


--Matches by pak and type
select *, group_concat(us.game, ',') from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
where ap.path_matches = 0
-- and us.game like 'MP1/1.00'
--and us.pak = 'TestAnim.pak' COLLATE NOCASE
and us.type = 'ANIM'
group by ap.hash
order by us.game, us.pak, ap.path

--Demo-only textures
with mp1_assets as (select * from asset_usages us where us.game like 'MP1/%')
select usd.*, ap.path, ap.path_matches from asset_usages usd
left join mp1_textures usr on usr.hash = usd.hash
inner join asset_paths ap on ap.hash = usd.hash
where usd.game like 'MP1D%'
-- and usd.type = 'TXTR'
and usr.type is null
group by usd.hash
order by ap.path


--particle textures
select ap.hash, ap2.path from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
inner join asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
inner join asset_usages us2 on ap2.hash = us2.hash
where ap.path_matches = 0
--and us.game like 'MP1/1.00'
and us.type = 'TXTR'
and us2.type in ('PART', 'SWHC', 'CRSC', 'DPSC', 'WPSC')
group by ap.hash
order by ap.path

--Nearby unmatched models
select ap.hash, ap.path, ap2.path from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
inner join asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
inner join asset_usages us2 on ap2.hash = us2.hash
where ap.path_matches = 0 and ap2.path_matches = 1
--and us.game like 'MP1/1.00'
and us.type in ('CMDL', 'CSKR', 'CINF')
and us2.type = 'ANCS'
group by ap.hash
order by ap2.path

--Unmatched room names
select * from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
where ap.path_matches = 0
--and us.game like 'MP1%'
and ap.path like '%/Worlds%' COLLATE NOCASE
and us.type = 'STRG'
group by ap.hash
order by ap.path

--Name but no path
select ap.path, assets.*, MAX(us.name), MAX(us.type), group_concat(us.game, ','), group_concat(us.pak, ',') from assets
inner join asset_usages us on assets.hash = us.hash
left join asset_paths ap on assets.hash = ap.hash
where coalesce(ap.path_matches, 0) = 0
GROUP BY assets.hash
HAVING SUM(us.name is not null) > 0 and SUM(us.game like 'MP1/1.00') > 0
order by MAX(us.type), MAX(us.name);

--Unmatched MP1 SCANs
select assets.*, MAX(us.name), ap.path, group_concat(us.game, ','), group_concat(us.pak, ',') from assets
inner join asset_usages us on assets.hash = us.hash
left join asset_paths ap on assets.hash = ap.hash
where coalesce(ap.path_matches, 0) = 0
GROUP BY assets.hash
HAVING SUM(us.game like 'MP1%') > 0 and MAX(us.type) = 'SCAN' order by path;

--Unmatched scan images
select assets.*, ap.path from assets
inner join asset_usages us on assets.hash = us.hash
left join asset_paths ap on assets.hash = ap.hash
where coalesce(ap.path_matches, 0) = 0
GROUP BY assets.hash
HAVING SUM(us.game like 'MP1%') > 0 and MAX(us.type) = 'TXTR' and ap.path like '$/ScannableObjects%' order by path;

--Type collisions
select assets.*, group_concat(us.type, ',') from assets
inner join asset_usages us on assets.hash = us.hash
GROUP BY assets.hash
HAVING count(distinct type) <> 1;

--Missing from paths
select assets.hash, MAX(us.name), MAX(us.type), group_concat(us.game, ','), group_concat(us.pak, ',') from assets
left join asset_usages us on assets.hash = us.hash
left join asset_paths ap on assets.hash = ap.hash
where ap.path is null
GROUP BY assets.hash

--MPR-only strings
with scans as
(
select ap.hash as hash, ap.path as path, ap.path_matches as path_matches from asset_paths ap
inner join asset_usages au on au.hash = ap.hash
where au.type = 'STRG'
group by ap.hash having SUM(au.game = 'MPR') > 0
)
select 'Total' as hash, '' as path, round(100.00 * SUM(scans.path_matches) / COUNT(hash), 2) as path_matches from scans
UNION ALL
select * from scans where path_matches <> 1 order by path_matches desc, path asc

--Unmatched MP1/2 shared files
select assets.*, ap.path, group_concat(us.game, ','), group_concat(us.pak, ',')  from assets
inner join asset_usages us on assets.hash = us.hash
inner join asset_paths ap on assets.hash = ap.hash
where ap.path_matches = 0
GROUP BY assets.hash
HAVING SUM(us.game = 'MP1/1.00') > 0 and SUM(us.game = 'MP2/NTSC') > 0
order by us.type, ap.path;

--Unmatched character assets
select ap_ancs.*, ap2.* from asset_references ar
inner join asset_paths ap_ancs on ar.source = ap_ancs.hash
inner join asset_paths ap2 on ar.target = ap2.hash
where ap_ancs.path like '%.acs'
and ap2.path not like '%.part'
and ap2.path not like '%.swsh.swhc'
and ap2.path not like '%.elsm.elsc'
and ap2.path not like '%.spsc'
and ap2.path not like '%.agsc'
and ap_ancs.path_matches <> ap2.path_matches
and (ap_ancs.path_matches = 1 or (ap2.path not like '$/Characters/Samus/cooked/%' or ap2.path like '%.ani'))
--and ar.game = 'MP1/1.00'
order by ar.game, ap_ancs.path

--Unmatched model textures
select ap_cmdl.*, ap2.* from asset_references ar
inner join asset_paths ap_cmdl on ar.source = ap_cmdl.hash
inner join asset_paths ap2 on ar.target = ap2.hash
where ap_cmdl.path like '%.cmdl'
and ap_cmdl.path_matches = 1 and ap2.path_matches = 0
and ar.game = 'MP1/1.00'
order by ap_cmdl.path

--Unmatched single-referenced textures
with singly_linked as(select * from asset_references ar group by ar.target having count(ar.source) = 1)
select ap_cmdl.*, ap2.*
from singly_linked ar
inner join asset_paths ap_cmdl on ar.source = ap_cmdl.hash
inner join asset_paths ap2 on ar.target = ap2.hash
where ap_cmdl.path_matches = 1 and ap2.path_matches = 0
and ar.game = 'MP1/1.00'
--and ap_cmdl.path like '%.cmdl'
and ap2.path like '%.txtr'
order by ap_cmdl.path

--Dark World scan strings
select aps.path, ap_strg.* from asset_references ar
inner join asset_paths aps on ar.source = aps.hash
inner join asset_paths apt on ar.target = apt.hash
inner join asset_references ar_strg on ar_strg.source = ar.target
inner join asset_paths ap_strg on ap_strg.hash = ar_strg.target
where aps.path like '%_dark.mrea'
and apt.path like '%.scan'
and apt.path_matches = 0
and ap_strg.path like '%.strg'
group by ar.target
having count(ar.source) = 1
order by aps.path

--Unmatched MP2 SCANs with matched strings
select * from asset_references ar
inner join asset_paths aps on ar.source = aps.hash
inner join asset_paths apt on ar.target = apt.hash
where apt.path like '%.strg'
and aps.path like '%.scan'
and apt.path_matches <> aps.path_matches
order by apt.path

--Unmatched MP2 logbook SCANs
select apt.* from asset_references ar
inner join asset_paths aps on ar.source = aps.hash
inner join asset_paths apt on ar.target = apt.hash
where apt.path like '%.scan'
and aps.path like '%.dat'
and apt.path_matches = 0
order by apt.path

--Unmatched FRME model textures
select apt.*, group_concat(aps.path) from asset_references ar
inner join asset_paths aps on ar.source = aps.hash
inner join asset_paths apt on ar.target = apt.hash
where apt.path like '%.txtr'
and (aps.path like '%GUI_ART%.cmdl')
and apt.path_matches = 0
group by apt.hash
order by apt.path

--Unmatched Trilogy strings
select * from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
where ap.path_matches = 0 and us.pak like '%Strings.pak'
group by ap.hash
order by ap.path

--Nearby unmatched ANIMs
select ap.hash, ap.path, ap2.path from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
inner join asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
inner join asset_usages us2 on ap2.hash = us2.hash
where ap.path_matches = 0 and ap2.path_matches = 1
and us.game like 'MP1/1.00'
and us.type = 'ANIM'
and us2.type = 'ANCS'
group by ap.hash
order by ap2.path

--Single room models
with single_asset_references as (
	select max(ar.source) as source, ar.target FROM asset_references ar group by ar.target having count(ar.source) = 1
)
select ap.hash, ap.path, ap2.path from asset_paths ap
inner join single_asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
where ap.path_matches = 0 and ap2.path_matches = 1
and ap.path like '%.cmdl'
and ap2.path like '%.mrea'
and ap2.path like '$/Worlds/%'
group by ap.hash,ap2.hash
order by ap2.path

--Single room particles
with single_asset_references as (
	select max(ar.source) as source, ar.target FROM asset_references ar group by ar.target having count(ar.source) = 1
)
select ap.hash, ap.path, ap2.path from asset_paths ap
inner join single_asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
where ap.path_matches = 0 and ap2.path_matches = 1
and (ap.path like '%.gpsm.part' OR ap.path like '%.elsm.elsc' OR ap.path like '%.swsh.swhc')
and ap2.path like '%.mrea'
and ap2.path like '$/Worlds/%'
group by ap.hash,ap2.hash
order by ap2.path

--Nearby unmatched PARTs
select IIF(ap2.path_matches, ap.hash, ap2.hash) as hash, IIF(ap2.path_matches, us.type, us2.type) as type, IIF(ap2.path_matches, ap2.path, ap.path) as path from asset_paths ap
inner join asset_usages us on ap.hash = us.hash
inner join asset_references ar on ar.source = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.target
inner join asset_usages us2 on ap2.hash = us2.hash
where ap.path_matches <> ap2.path_matches
--and us.game like 'MP1/1.00'
and us.type in ('PART', 'ELSC', 'SWHC', 'CRSC', 'WPSC', 'DPSC', 'CMDL')
and us2.type in ('PART', 'ELSC', 'SWHC', 'CRSC', 'WPSC', 'DPSC', 'CMDL')
group by IIF(ap2.path_matches, ap.hash, ap2.hash)
order by IIF(ap2.path_matches, ap2.path, ap.path)

--textures referenced by both matched and unmatched particles
with matched_particles as (select * from asset_paths ap where ap.path_matches = 1 and ap.path like '%.gpsm.part'),
unmatched_particles as (select * from asset_paths ap where ap.path_matches = 0 and ap.path like '%.gpsm.part')

select apt.*, apmp.path, group_concat(apup.hash, ', ') from asset_paths apt
inner join asset_references arm on arm.target = apt.hash
inner join asset_references aru on aru.target = apt.hash
inner join matched_particles apmp on apmp.hash = arm.source
inner join unmatched_particles apup on apup.hash = aru.source
where apt.path_matches and apt.path like '%.txtr'
and aru.game = 'MP1/1.00'
group by apt.hash, apmp.hash
order by apt.path, apmp.path

--Unmatched character particles
select aps.path, apt.* from asset_references ar
inner join asset_paths aps on ar.source = aps.hash
inner join asset_paths apt on ar.target = apt.hash
where apt.path like '%.gpsm.part'
and (aps.path like '%.evnt' or aps.path like '%.acs')
and apt.path_matches = 0
and ar.game = 'MP2/NTSC'
group by aps.hash, apt.hash
order by rtrim(aps.path, replace(aps.path, '/', '')) COLLATE NOCASE, apt.path -- fancy string manipulation to remove filename from path

--unmatched character particles v2
WITH RECURSIVE deps_recursive(root, hash, path, path_matches, rel_path) AS (
    SELECT path as root,*, printf('%05d', rowid) as rel_path from asset_paths where path like '%.acs' and path_matches = 1

    UNION ALL

    SELECT root, ap.*, rel_path || '/' || printf('%05d', ar.rowid) as rel_path from asset_paths ap
	inner join asset_references ar ON ar.target = ap.hash and (
		ap.path like '%.evnt' or
		ap.path like '%.part' or 
		ap.path like '%.elsc' or
		ap.path like '%.swhc' or 
		ap.path like '%.crsc' or 
		ap.path like '%.spsc'
	)
	join deps_recursive dr on ar.source = dr.hash
)
SELECT root, hash, path FROM deps_recursive where path_matches = 0 group by root, hash order by rel_path;

--particle models
select ap.hash, ap.path, ap2.path from asset_paths ap
inner join asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
where
ap.path_matches = 0 and
--ap2.path_matches = 1 and
ap.path like '%.cmdl' and
ap2.path like '%.gpsm.part'
group by ap.hash,ap2.hash
order by ap2.path

--gib models
select ap.hash, ap.path, ap2.path, ap3.path from asset_paths ap
inner join asset_references ar on ar.target = ap.hash
inner join asset_paths ap2 on ap2.hash = ar.source
inner join asset_references ar2 on ar2.source = ar.target
inner join asset_paths ap3 on ap3.hash = ar2.target
where
ap.path_matches = 0 and
--ap2.path_matches = 1 and
ap.path like '%.cmdl' and
ap2.path like '%.gpsm.part' and
ap3.path like '%.txtr' and
ap3.path like '$/Characters/%'
group by ap.hash,ap2.hash
order by ap3.path, ap2.path

--fetch all unmatched txtr deps
with single_asset_references as (
	select max(ar.source) as source, ar.target FROM asset_references ar group by ar.target having count(ar.source) = 1
)
select ap2.path || IIF(ap2.path_matches, '', '!!') as path, ap2.hash, us.type
from asset_paths ap
inner join single_asset_references ar on ar.source = ap.hash
inner join asset_usages us on us.hash = ar.target
inner join asset_paths ap2 on ap2.hash = ar.target
where ap.hash = '404804D9' COLLATE NOCASE
--and us.game = 'MP1/1.00'
and ap2.path_matches = 0 and ap2.path like '%.txtr'
group by ap2.hash
order by us.type, ap2.path

--Textures referenced by room
select * from asset_references ar 
inner join asset_paths ap on ar.target = ap.hash
where ar.source = 'b9abcd56' COLLATE NOCASE
and ap.path_matches = 0
and ar.game = 'MP1/1.00'
and ap.path like '%.txtr'
order by ap.path