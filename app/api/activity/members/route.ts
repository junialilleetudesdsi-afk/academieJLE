import {NextRequest,NextResponse} from 'next/server';
import {currentMember} from '../../../../lib/session';
import {accessStatus} from '../../../../lib/access.mjs';
import {pool,ensureAttempts} from '../../../../lib/db';
import {ensureMembers,POLES} from '../../../../lib/membership';
import {validReportWeek} from '../../../../lib/report-week.mjs';
export const dynamic='force-dynamic';
const reply=(body:unknown,status=200)=>NextResponse.json(body,{status,headers:{'Cache-Control':'private, no-store'}});
export async function GET(req:NextRequest){
 try{
  const member=await currentMember(req.headers),status=accessStatus(member,true);
  if(status!==200)return reply({error:status===401?'Connexion nécessaire.':'Détail réservé aux administrateurs.'},status);
  const pole=req.nextUrl.searchParams.get('pole'),week=req.nextUrl.searchParams.get('week');
  if(!POLES.includes(pole as typeof POLES[number])||!validReportWeek(week))return reply({error:'Pôle ou semaine invalide.'},400);
  await ensureMembers();await ensureAttempts();
  const {rows}=await pool!.query(`SELECT m.user_id AS id,u.name,m.post,count(a.id)::int AS attempts,
   COALESCE(sum(a.score),0)::int AS score,COALESCE(sum(a.total),0)::int AS total
   FROM jle_members m JOIN "user" u ON u.id=m.user_id
   LEFT JOIN jle_attempts a ON a.user_id=m.user_id
    AND a.created_at>=($2::date::timestamp AT TIME ZONE 'Europe/Paris')
    AND a.created_at<(($2::date+7)::timestamp AT TIME ZONE 'Europe/Paris') AND a.created_at<=NOW()
   WHERE m.pole=$1 GROUP BY m.user_id,u.name,m.post ORDER BY attempts DESC,u.name,m.user_id`,[pole,week]);
  return reply({pole,week,members:rows});
 }catch{return reply({error:'Détail des membres indisponible.'},503)}
}
