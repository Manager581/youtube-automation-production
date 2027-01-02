// cut.m - cuts the main subject out of a picture with macOS's own Vision framework (nothing is downloaded).
//   cut IN.png OUT_mask.png [IN2 OUT2 ...]      -> 8 bit grey mask in the size of the picture, white = subject
// build: clang -O2 -fobjc-arc -framework Foundation -framework Vision -framework CoreVideo -framework CoreGraphics -framework ImageIO -Wno-everything -o cut cut.m
#import <Foundation/Foundation.h>
#import <Vision/Vision.h>
#import <ImageIO/ImageIO.h>
// the command line tools' SDK is older than the system, so the two classes are declared here and looked up while running
@interface PUMask : NSObject
@property(readonly) NSIndexSet*allInstances; - (CVPixelBufferRef)generateScaledMaskForImageForInstances:(NSIndexSet*)i fromRequestHandler:(VNImageRequestHandler*)h error:(NSError**)e CF_RETURNS_RETAINED; @end
int main(int c,char**v){ @autoreleasepool{ for(int i=1;i+1<c;i+=2){ NSURL*u=[NSURL fileURLWithPath:@(v[i])]; VNImageRequestHandler*h=[[VNImageRequestHandler alloc] initWithURL:u options:@{}]; VNRequest*r=[NSClassFromString(@"VNGenerateForegroundInstanceMaskRequest") new]; NSError*e=nil;
  if(![h performRequests:@[r] error:&e]||!r.results.count){ fprintf(stderr,"cut: no subject in %s %s\n",v[i],e.description.UTF8String?:""); continue; } PUMask*o=(id)r.results.firstObject; CVPixelBufferRef m=[o generateScaledMaskForImageForInstances:o.allInstances fromRequestHandler:h error:&e]; if(!m){ fprintf(stderr,"cut: %s\n",e.description.UTF8String); continue; }
  CVPixelBufferLockBaseAddress(m,1); size_t W=CVPixelBufferGetWidth(m),H=CVPixelBufferGetHeight(m),R=CVPixelBufferGetBytesPerRow(m); float*p=CVPixelBufferGetBaseAddress(m); uint8_t*q=malloc(W*H); for(size_t y=0;y<H;y++) for(size_t x=0;x<W;x++){ float a=((float*)((char*)p+y*R))[x]; q[y*W+x]=a<=0?0:a>=1?255:a*255+.5f; } CVPixelBufferUnlockBaseAddress(m,1);
  CGColorSpaceRef g=CGColorSpaceCreateDeviceGray(); CGContextRef x=CGBitmapContextCreate(q,W,H,8,W,g,kCGImageAlphaNone); CGImageRef im=CGBitmapContextCreateImage(x); CGImageDestinationRef d=CGImageDestinationCreateWithURL((__bridge CFURLRef)[NSURL fileURLWithPath:@(v[i+1])],CFSTR("public.png"),1,NULL); CGImageDestinationAddImage(d,im,NULL); CGImageDestinationFinalize(d); fprintf(stderr,"cut: %s %zux%zu, %lu subject(s)\n",v[i+1],W,H,(unsigned long)o.allInstances.count); } } return 0; }
