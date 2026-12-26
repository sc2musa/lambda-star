"""Record the actual CreateGame argument/response at the pinned Controller boundary."""
from __future__ import annotations
import base64,hashlib,zlib
from pathlib import Path
from .common import now,write_json,sha256

def packed(message,prefix):
 raw=message.SerializeToString()
 return {prefix+'_zlib_base64':base64.b64encode(zlib.compress(raw)).decode(),prefix+'_sha256':hashlib.sha256(raw).hexdigest(),prefix+'_bytes':len(raw)}

async def create_with_receipt(server,game_map,players,*,realtime,random_seed,disable_fog,output,manifest):
 original=server._execute;path=Path(output)/'create-game-request.json';seen=[]
 if path.exists():raise RuntimeError('CreateGame already recorded; no repeated launch')
 async def record(*args,**kwargs):
  if args or set(kwargs)!={'create_game'} or seen:raise RuntimeError('Unexpected/repeated CreateGame boundary')
  request=kwargs['create_game'];seen.append(request)
  receipt={'schema':'sc2-create-game-request-v1','started_utc':now(),**packed(request,'request'),'response_zlib_base64':None,'response_sha256':None,'response_bytes':None,'completed':False,'scope':'Actual RequestCreateGame passed to fixed Controller._execute and returned outer Response; not an independent wire packet capture'}
  write_json(path,receipt);manifest['create_game_request_ref']={'path':path.name,'sha256':sha256(path)}
  try:
   response=await original(*args,**kwargs)
   receipt.update(packed(response,'response'));receipt.update(completed=True,finished_utc=now())
   return response
  except BaseException as exc:
   receipt.update(exception=repr(exc),finished_utc=now());raise
  finally:
   write_json(path,receipt);manifest['create_game_request_ref']={'path':path.name,'sha256':sha256(path)}
 server._execute=record
 try:
  response=await server.create_game(game_map,players,realtime=realtime,random_seed=random_seed,disable_fog=disable_fog)
  if len(seen)!=1:raise RuntimeError('No bound CreateGame request')
  return response
 finally:server._execute=original
