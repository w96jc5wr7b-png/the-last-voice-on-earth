"""Paints every background locally (DreamShaper XL Lightning, OpenRAIL++-M). WORK = folder with m/xl. python backgrounds.py [name[:seed] ...]"""
import os,sys,time,torch
from diffusers import StableDiffusionXLPipeline,DPMSolverSDEScheduler,EulerDiscreteScheduler
W=os.environ['WORK'];OUT=W+'/bg';os.makedirs(OUT,exist_ok=True)
ST='detailed 3d animated film background, stylized cgi environment, rich textures, soft cinematic light, empty scene, nobody'
P={
'street':'narrow barangay street in the Philippines on a bright sunny morning, straight concrete road seen from the middle, small concrete houses with rusty corrugated metal roofs, coconut palm trees, electric posts with tangled wires, potted plants, blue sky with fluffy clouds',
'sari':'small filipino sari-sari store front, wooden counter window with hanging colorful snack packets, tarpaulin awning, sunny morning, concrete ground in front, plants',
'gate':'green metal gate and concrete fence of a filipino middle class house, bougainvillea flowers, sunny morning, concrete driveway in the foreground, palm tree',
'gate2':'front door of a townhouse with white wall and brown wooden door, potted plants, harsh afternoon sun, tiled porch in foreground, philippines',
'homeext':'front view of a wide one story humble filipino family house, painted turquoise hollow block walls, brown wooden door in the center, two windows, rusty corrugated metal roof, small porch, potted plants, clothesline, sunny morning, dirt yard in the foreground, coconut trees behind',
'homenight':'small humble filipino house at night, warm yellow light glowing from the windows and open door, corrugated metal roof, potted plants, dark blue night sky with stars, dirt yard foreground',
'sala':'interior of a humble filipino living room, pale green painted concrete wall, framed family photos, jalousie window with thin curtain, electric fan, small shelf, warm daylight, bare tiled floor in the foreground',
'dining':'interior of a humble small filipino kitchen, pale yellow wall, wooden shelves with plates and pots, window with morning sunlight, calendar on the wall, bare floor in the foreground',
'bedroom':'interior of a small poor bedroom at night, plywood wall, small window with blue moonlight, clothes hanging on nails, dark, bare wall in the middle',
'park':'town plaza park in the philippines, late afternoon golden light, acacia trees, paved walkway, benches in the background, flowers',
'milktea':'interior of a cute small milk tea shop, counter with menu boards, pastel colors, warm hanging lamps, plants, tiled floor foreground',
'school':'front gate of a public elementary and high school in the philippines, cream and green building, flagpole, big trees, sunny morning, concrete road in the foreground',
'gameroom':'teenager bedroom interior with computer desk, two glowing monitors, led strip lights purple and blue, posters on the wall, beanbag, wooden floor foreground',
'traffic':'heavy traffic jam on a wide manila highway at noon, rows of colorful jeepneys buses and cars in the background, hazy hot sky, blazing sun, overpass and billboards, asphalt in the foreground',
'wall':'roadside in the philippines, old concrete wall with moss, sidewalk, electric post, weeds, hot afternoon sun, asphalt road in the foreground',
'boutique':'interior of a small dress shop, racks of colorful childrens dresses, warm lights, wooden floor foreground, pink wall, shelves',
'alley':'narrow alley street in the philippines at dusk, purple orange sky, one flickering street light, closed metal roll up doors, concrete walls, empty road foreground, eerie',
'darkroad':'empty dark provincial road at night in the philippines, single orange streetlight, tall grass and trees on both sides, wet asphalt foreground, moonlight, ominous, fog',
'sunset':'straight country road in the philippines at golden sunset, rice fields on both sides, coconut palm trees, mountains, huge orange sky with clouds',
'citynight':'provincial town street at night in the philippines seen from the middle of the road, small closed sari-sari stores with rolled up shutters, low concrete houses, warm yellow street lamps, electric posts with tangled wires, parked tricycle, palm trees, no signs, no text',
'asphalt':'top down photo of plain grey asphalt road surface at night, fine gravel texture, soft pale moonlight, slightly wet, flat, uniform, no objects',
}
WIDE={
'w_morning':'side view of a row of small colorful filipino houses, sari-sari store, concrete fences, corrugated metal roofs, plants, coconut trees behind, electric posts, bright blue morning sky, long concrete sidewalk and road at the bottom',
'w_night':'side view of a row of closed shops and concrete walls in the philippines at night, few street lights, trees, dark blue sky, empty sidewalk and asphalt road at the bottom, ominous',
'w_sunset':'side view of rice fields, coconut palm trees and distant mountains at golden sunset, orange sky, asphalt road at the bottom',
}
NEG='people, person, human, man, woman, child, animal, text, letters, watermark, logo, blurry, lowres, frame, border'
LIFT=dict(darkroad=1.75,bedroom=1.7,alley=1.3,homenight=1.35,w_night=1.4,citynight=1.3)   # night sets are opened up so the action reads
if __name__=='__main__':
    p=StableDiffusionXLPipeline.from_pretrained(W+'/m/xl',torch_dtype=torch.bfloat16,variant='fp16');p.scheduler=EulerDiscreteScheduler.from_config(p.scheduler.config,timestep_spacing='trailing');p.unet.to(memory_format=torch.channels_last);p.set_progress_bar_config(disable=True)
    q=sys.argv[1:] or [k for k in [*P,*WIDE]]
    for a in q:
        n,_,s=a.partition(':');f=f'{OUT}/{n}.jpg'
        if os.path.exists(f) and not s: continue
        t=time.time();w=n in WIDE;g=torch.Generator().manual_seed(int(s or 5))
        lat=p((WIDE if w else P)[n]+', '+ST,negative_prompt=NEG,width=1536 if w else 768,height=768 if w else 1344,num_inference_steps=5,guidance_scale=1.0,generator=g,output_type='latent').images;t1=time.time()
        with torch.no_grad(): im=p.vae.decode(lat/p.vae.config.scaling_factor).sample.float()
        p.image_processor.postprocess(im)[0].point(lambda v:round(255*(v/255)**(1/LIFT.get(n,1)))).save(f,quality=94);print(n,round(t1-t),round(time.time()-t),'s',flush=True)
