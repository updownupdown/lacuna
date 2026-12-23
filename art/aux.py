"""Height and distance maps for the outdoor spots: the live water needs to know what stands where."""
import os; os.environ.setdefault('SPP', '1')
from island import *
def aux_mat():
    q = N('aux'); p = q.sep(q.pos())[2]; lp = q.add('LightPath').outputs['Ray Length']; c = q.add('CombineColor'); q.l.new(q.math('ADD', p, 100), c.inputs[0]); q.l.new(lp, c.inputs[1]); ix = q.add('ObjectInfo').outputs['Object Index']; q.l.new(q.math('LESS_THAN', q.math('ABSOLUTE', q.math('SUBTRACT', ix, 9)), .5), c.inputs[2])
    e = q.add('Emission'); q.l.new(c.outputs[0], e.inputs[0]); o = q.n.get('Material Output'); q.l.new(e.outputs[0], o.inputs[0]); return q.m
if __name__ == '__main__':
    s = reset(); build('high', 1.8); s.view_layers[0].material_override = aux_mat(); s.cycles.use_denoising = False; s.cycles.use_adaptive_sampling = False; s.render.filter_size = .01; s.cycles.pixel_filter_type = 'BOX'; s.cycles.filter_width = .01
    s.cycles.max_bounces = 0
    w = bpy.data.worlds.new('k'); s.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[1].default_value = 0
    for n in (sys.argv[1].split(',') if len(sys.argv) > 1 else NODES): x, y, z = NODES[n]; pano((x, y, z + EYE)); from age import age_all; back = age_all((x, y, z + EYE), 26, 1.0); render('aux_' + n); back()
