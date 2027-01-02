import sys, time, torch, logging, os
from ltx_core.allocator_trim_strategy import AllocatorTrimStrategy
MODE=os.environ.get('MODE','keep')
S2={'stage_2_sigmas':torch.tensor([float(x) for x in os.environ['S2'].split(',')])} if os.environ.get('S2') else {}
import ltx_pipelines.a2vid_two_stage as m
from ltx_pipelines.utils.constants import DISTILLED_SIGMAS
logging.basicConfig(level=logging.WARNING)
W='/workspace/w/'
BASE=(['--compile'] if os.environ.get('COMPILE') else [])+['--checkpoint-path',W+'ltx-2.3-22b-distilled-1.1.safetensors','--distilled-lora',W+'ltx-2.3-spatial-upscaler-x2-1.1.safetensors','0.0','--spatial-upsampler-path',W+'ltx-2.3-spatial-upscaler-x2-1.1.safetensors','--gemma-root',W+'gemma','--quantization','fp8-cast','--frame-rate','25','--seed',os.environ.get('SEED','42'),'--video-cfg-guidance-scale','1.0','--video-stg-guidance-scale','0.0','--a2v-guidance-scale','1.0','--num-inference-steps','8']
import json
CL=json.load(open('/workspace/in/clips.json'))
P={'youssef':'A young man with a short beard, seen from the chest up, faces the camera and speaks calmly, with clear natural lip sync to the audio. He closes his mouth when there is silence. Small natural head movements, static camera, 3D animated film style.'}
VAR=os.environ.get('VAR','first'); A2V=float(os.environ.get('A2V','1.0')); SUF=os.environ.get('SUF','')
def job(k):
    fr=CL[k]['frames'+SUF]; img='/workspace/in/youssef.jpg'
    a=BASE+['--prompt',P['youssef'],'--audio-path',f'/workspace/in/{k}{SUF}.wav','--height','768','--width','576','--num-frames',str(fr),'--output-path',f'/workspace/out/{k}.mp4','--image',img,'0','1.0']
    if VAR=='loop': a+=['--image',img,str(fr-1),'1.0']
    if VAR=='guide': a+=['--image',img,str(fr-1),os.environ.get('GS','0.7'),'guide']
    return k,a
ONLY=json.load(open(os.environ['ONLY'])) if os.environ.get('ONLY') else None
JOBS=[job(k) for k in sorted(CL,key=lambda k:CL[k]['frames']) if ONLY is None or k in ONLY]
def parse(argv):
    global params
    sys.argv=['x']+argv; params=m.resolve_cli_params()
    parser=m.add_chunk_layout_args(m.add_keyframe_decode_arg(m.add_generated_keyframes_arg(m.build_a2vid_arg_parser(params))))
    sys.argv=['x']+argv; args=parser.parse_args(); return parser,args
with torch.inference_mode():
    parser,args=parse(JOBS[0][1]); t0=time.time()
    pipe=m.A2VidPipelineTwoStage(model_paths=args.model_paths,distilled_lora=[],spatial_upsampler_path=args.spatial_upsampler_path,loras=(),quantization=args.quantization,compilation_config=args.compile,offload_mode=args.offload_mode,prompt_enhancer_gemma_root=args.prompt_enhancer_gemma_root,diffvae_optimization=args.diffvae_optimization,**({'alloc_trim_strategy':AllocatorTrimStrategy.DEFER} if MODE=='defer' else {}))
    # 1. the text of the prompt is read once per tutor, before the big model takes the memory
    enc=pipe.prompt_encoder; cache={}
    if os.environ.get('GEMMA_OFFLOAD'):   # 24 GB cards: the text model is read in pieces, once, at the start
        from ltx_pipelines.utils.blocks.prompt_encoder import PromptEncoder
        OM=type(args.offload_mode); enc=PromptEncoder(args.model_paths,pipe.dtype,pipe.device,offload_mode=OM.CPU)
    def cached(prompts,**kw):
        k=tuple(prompts)
        if k not in cache: cache[k]=enc(prompts,**kw)
        return cache[k]
    for who in P: cached([P[who],args.negative_prompt],enhance_first_prompt=False,enhance_static_cache=args.enhance_static_cache,enhance_prompt_image=None)
    pipe.prompt_encoder=cached
    # 2. the big model stays in memory between the two stages and from one clip to the next
    if MODE!='base':
        aw={}; pipe.stage_1=pipe.stage_1.with_active_weights(aw); pipe.stage_2=pipe.stage_2.with_active_weights(aw)
    print('PIPE',MODE,round(time.time()-t0),flush=True)
    if os.environ.get('N'): JOBS=[j for j in JOBS if any(k in j[0] for k in os.environ['N'].split(','))]
    for name,argv in JOBS:
        name=name+os.environ.get('TAG',''); argv=[a.replace('/workspace/out/','/workspace/out/'+os.environ.get('TAG','')) if a.endswith('.mp4') else a for a in argv]
        try:
            parser,args=parse(argv); t0=time.time(); hdr=m.resolve_hdr_color_space(images=args.images,hdr=args.hdr)
            nf,amd=m.resolve_a2vid_duration_or_exit(parser,args,default_num_frames=params.num_frames)
            g=m.MultiModalGuiderParams(cfg_scale=1.0,stg_scale=0.0,rescale_scale=args.video_rescale_scale,modality_scale=A2V,skip_step=args.video_skip_step,stg_blocks=args.video_stg_blocks)
            chunks,_,_=pipe.stream_chunks(prompt=args.prompt,negative_prompt=args.negative_prompt,seed=args.seed,height=args.height,width=args.width,num_frames=nf,frame_rate=args.frame_rate,num_inference_steps=8,video_guider_params=g,images=args.images,vae_dtype=m.vae_dtype_for_hdr(hdr,torch.bfloat16),color_space=hdr,tiling_config=m.AUTO_TILING,enhance_prompt=False,enhance_static_cache=args.enhance_static_cache,audio_path=args.audio_path,audio_start_time=args.audio_start_time,audio_max_duration=amd,max_batch_size=args.max_batch_size,chunk_config=m.chunk_config_from_args(args),generated_keyframes=args.num_generated_keyframes,decode_with_keyframes=args.decode_with_keyframes,stage_1_sigmas=DISTILLED_SIGMAS,**S2)
            m.encode_media_segments(chunks,fps=args.frame_rate,output_path=args.output_path,video_chunks_number=None,color_space=hdr,video_marker=None)
            print('JOB',name,'OK',round(time.time()-t0,1),'s',flush=True)
        except Exception as e:
            import traceback; traceback.print_exc(); print('JOB',name,'FAIL',repr(e)[:300],flush=True)
print('FAST_DONE',flush=True)
