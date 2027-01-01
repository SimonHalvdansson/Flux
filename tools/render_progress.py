"""Translate the Flux packers' own milestones into a read-only studio timeline.

Use only the log for this run. Saved Blender files may be from an older design
and a city can already be live in the app before the next bake starts.
"""
import re

LIGHTS = ('evening', 'day', 'night', 'dawn', 'dusk')


def describe(text, *, started, stage='', city=True, separate=False, light=False, checks=True):
    """Describe a complete batch log, or the current stage log of scene_queue.

    The regular worker advances on GPU release, so its last step includes the
    overlapping CPU encoders. External checked batches run explicit validation
    and mesh compression. A phase is complete only when its successor starts.
    """
    steps = [] if light else ['Geometry', 'Portrait', 'Wide']
    steps += ['3D model', 'Packing']
    if checks:
        steps += ['Checks', 'Compress']

    wide_ready = 'Wide geometry verified' in text
    encoding = 'Portrait GPU released' in text and not re.search(r'^Packed \w+ portrait', text, re.M)
    packed = len(set(re.findall(r'^Encoded painting (\w+)', text, re.M)) & set(LIGHTS))

    def at(step, processor, label):
        item = dict(steps=steps, index=steps.index(step), processor=processor, label=label, started=started)
        if wide_ready:
            item['wideReady'] = True
        if encoding and step == '3D model':
            item['processor'] = 'CPU + GPU' if 'GPU' in processor else 'CPU'
            item['label'] += ' · encoding portrait'
            if packed:
                item['label'] += f' {packed}/5'
        return item

    if checks and re.search(r'^DONE \w+ [\d.]+s', text, re.M):
        return at('Compress', 'CPU', 'Compressing the mesh')
    if checks and 'studio/accept.py' in text:
        return at('Checks', 'CPU', 'Checking both views')
    if stage == 'export':
        return at('Packing', 'CPU', 'Exporting studio models')
    if stage == 'encoding' and not text:
        return at('Packing', 'CPU', 'Finishing the files')

    models = stage.startswith('models') or stage == 'encoding' or 'pack_models.py' in text or light
    if not models:
        wide = stage == 'landscapes wide' or not wide_ready and (
            re.search(r'^Packed \w+ portrait', text, re.M) or '--camera wide' in text)
        if wide:
            text = text.rsplit(' portrait', 1)[-1]
            packed = len(set(re.findall(r'^Encoded painting (\w+)', text, re.M)) & set(LIGHTS))
            if city:
                return at('Wide', 'CPU', 'Building landscape depth and masks')
        step = 'Wide' if wide else 'Portrait'
        images = set(re.findall(r'hill_(evening|day|night|dawn|dusk)\.png', text))
        foreground = set(re.findall(r'wind_(evening|day|night|dawn|dusk)\.png', text))
        device = 'CPU' if 'Cycles CPU' in text else 'GPU'
        if 'Blender quit' in text or 'Portrait GPU released' in text or packed:
            label = 'Encoding the landscape' if wide else 'Encoding the portrait'
            return at(step, 'CPU', label+(f' · {packed}/5 saved' if packed else ''))
        if foreground:
            return at(step, device, f'Rendering {step.lower()} foreground · {len(foreground)}/5 saved')
        if images or 'motion.mask pixels' in text or 'water.mask pixels' in text:
            return at(step, device, f'Rendering {step.lower()} · {len(images)}/5 saved')
        if wide:
            return at(step, 'CPU', 'Preparing landscape geometry')
        if 'Portrait geometry verified' in text:
            return at('Geometry', 'CPU', 'Loading prepared geometry and building masks')
        return at('Geometry', 'CPU', 'Building depth and masks' if 'Saved as' in text else 'Building scene geometry')

    text = text.rsplit('pack_models.py', 1)[-1]
    if stage in ('models portrait', 'models wide'):
        view = 'Portrait' if stage.endswith('portrait') else 'Landscape'
        last = view == 'Landscape'
    elif separate and 'Baked cover' in text:
        # Each separate camera has its own atlas. Its CPU packing ends
        # before Blender opens the second file in a single batch.
        wide = text.split('Baked cover', 1)[1]
        last = 'Read blend:' in wide
        if last:
            text = wide
        view = 'Landscape' if last else 'Portrait'
    else:
        view, last = '3D', not separate

    if 'Mapping surfaces alongside the environment' in text and 'Environment complete' not in text:
        if 'Staggered GPU passes' in text:
            return at('3D model', 'GPU', 'Lighting the environment and surfaces')
        if 'Small faces seen' in text:
            return at('3D model', 'GPU', 'Finishing the environment · surfaces mapped')
        return at('3D model', 'CPU + GPU', 'Mapping surfaces and lighting the environment')
    if 'Baked cover' in text or 'Charts:' in text or stage == 'encoding':
        count = text.count('.avif ')
        label = ('Recovering surface colours' if count >= 5 else
                 f'Encoding textures · {count}/5 saved' if count else
                 'Matching painted colours' if 'Matching ' in text else 'Packing the mesh')
        return at('Packing' if last else '3D model', 'CPU', label if last else 'Portrait · '+label)
    baked = len(re.findall(r'^Baked (?:evening|day|night|dawn|dusk)', text, re.M))
    if baked or 'Small faces seen' in text or 'Baking map saved' in text:
        return at('3D model', 'GPU', f'{view} surface bake · {baked}/5 saved' if baked < 5 else 'Baking coverage')
    if 'In frustum' in text or 'Baking ' in text or 'Islands ' in text:
        return at('3D model', 'CPU', 'Mapping visible surfaces')
    layers = re.findall(r"[/\\]([a-z]+)(?:_(\d+))?_(?:evening|day|night|dawn|dusk)\.png", text)
    if layers and 'Blender quit' not in text:
        kind, depth = layers[-1]
        group = kind + (' '+depth if depth else '')
        return at('3D model', 'GPU', f'{view} layers · {group} · {len(layers)} saved')
    return at('3D model', 'CPU', 'Preparing the 3D model')
