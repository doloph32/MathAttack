"""Compose pixel artwork, UI shapes and type at their own resolutions."""
import json
import sys

import pygame as pg

RGBA = (0xff,0xff00,0xff0000,0xff000000)


def _scale_into(target, image, scale):
    # Pygbag's smooth scaler can pack enlarged rows together when writing
    # to a subregion with a wider parent. Blit a contiguous result instead.
    padded = target.get_pitch() != target.get_width()*target.get_bytesize()
    if (scale is pg.transform.smoothscale and padded) or image.get_masks()!=target.get_masks():
        target.blit(scale(image,target.get_size()),(0,0))
    else:
        scale(image,target.get_size(),target)


def backdrop(target, image, scale=pg.transform.scale):
    """Draw a scene once, directly from its pixel grid to the output grid."""
    canvas = target.get_abs_parent()
    if isinstance(canvas, Canvas):
        area = pg.Rect(target.get_abs_offset(),target.get_size())
        canvas.scenes.append((image,area,scale))
        target.fill((0,0,0,0))
    else:
        _scale_into(target,image,scale)


def title_shade(target, image):
    """The UI was just cleared, so copy the gradient's alpha without blending."""
    if isinstance(target, Canvas):
        if target.shade_source is not image:
            target.shade_source = image
            target.shade = image.convert(target)
            target.shade.set_alpha(None)
        image = target.shade
    target.blit(image,(0,0))


class Canvas(pg.Surface):
    """Transparent logical UI with artwork beneath it and sharp text above it."""
    def __init__(self,size):
        self.browser_draw = None
        if sys.platform=="emscripten":
            from platform import window
            self.browser_draw = getattr(window,"briarbellFrame",None)
        if self.browser_draw:
            super().__init__(size,pg.SRCALPHA,32,RGBA)
        else:
            super().__init__(size,pg.SRCALPHA)
        self.scenes = []
        self.labels = []
        self.overlay = None
        self.last_text = None
        self.shade_source = None

    def label(self,msg,rect,size,style,color):
        self.labels.append((msg,rect,size,style,color))

    def _glyphs(self,target,labels):
        # Use the original layout's text bounds for alignment. Rasterize
        # glyphs at the final size instead of enlarging a low-res bitmap.
        from chapter_ui import font
        sx = target.get_width()/self.get_width()
        sy = target.get_height()/self.get_height()
        factor = min(sx,sy)
        for msg,rect,size,style,color in labels:
            face = font(max(1,round(size*factor)),style)
            image = face.render(msg,True,color)
            center = round((rect.x+rect.w/2)*sx),round((rect.y+rect.h/2)*sy)
            if image.get_width():
                yield image,image.get_rect(center=center)

    def paint_labels(self,target,area=None):
        pending,self.labels = self.labels,[]
        if area is not None:
            self.labels = [label for label in pending if not label[1].colliderect(area)]
            pending = [label for label in pending if label[1].colliderect(area)]
        for image,dest in self._glyphs(target,pending):
            target.blit(image,dest)

    def _regions(self,screen):
        size = screen.get_size()
        sx,sy = size[0]/self.get_width(),size[1]/self.get_height()
        # A preview or a battle can sit inside a modal over the full world.
        # Round shared edges together so adjoining regions stay contiguous.
        for image,area,scale in self.scenes:
            left,top = round(area.left*sx),round(area.top*sy)
            dest = pg.Rect(left,top,round(area.right*sx)-left,round(area.bottom*sy)-top)
            if not dest.w or not dest.h:
                continue
            yield image,dest,scale

    def _browser_frame(self,screen):
        # Keep temporary glyphs and format conversions alive until the
        # synchronous browser call has copied the pixels out of WASM.
        sources = []
        def layer(image,dest,smooth=False):
            if image.get_bytesize()!=4 or image.get_masks()[:3]!=RGBA[:3]:
                image = image.convert(self)
            sources.append(image)
            return (image._pixels_address,image.get_pitch()//4,*image.get_size(),
                    not image.get_masks()[3],*dest,smooth)

        images = [layer(image,dest,scale is pg.transform.smoothscale)
                  for image,dest,scale in self._regions(screen)]
        images.append(layer(self,screen.get_rect(),True))
        # Most frames have identical text, even while the world is moving.
        text = None
        stamp = (screen.get_size(),self.labels)
        if stamp!=self.last_text:
            text = [layer(image,dest) for image,dest in self._glyphs(screen,self.labels)]
        if not self.browser_draw(json.dumps((images,text))):
            return False
        self.last_text = stamp
        self.labels = []
        self.scenes.clear()
        return True

    def present(self,screen):
        """Return true if the browser already presented this frame."""
        if self.browser_draw:
            if self._browser_frame(screen):
                return True
            self.browser_draw = None
        size = screen.get_size()
        for image,dest,scale in self._regions(screen):
            _scale_into(screen.subsurface(dest),image,scale)
        self.scenes.clear()
        if self.get_size()==size:
            screen.blit(self,(0,0))
        else:
            if self.overlay is None or self.overlay.get_size()!=size:
                self.overlay = pg.Surface(size,pg.SRCALPHA)
            pg.transform.smoothscale(self,size,self.overlay)
            screen.blit(self.overlay,(0,0))
        self.paint_labels(screen)
        return False
