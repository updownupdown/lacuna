// Game state and rules. No DOM here, so the whole game can be played by a test.
import * as L from './logic.js';

export const seaTank = L.seaTank;
export const fresh = () => ({
  v: 1, node: 'landing', from: null, tide: 'high', flags: {}, tanks: [...L.TANKS.start], chest: Array(8).fill(0),
  drum5: Array(5).fill(0), drum8: [1, -1, 1, -1, 1, -1, 1, -1], hour: 3, clock: [4, -9], reading: Array(3).fill(null), creed: Array(3).fill(null),
  gauge: Array(4).fill(0), scale: {}, rub: [], glyphs: [], notes: {}, memo: '', papers: ['letter'], start: Date.now(), played: 0,
});
const EYE = 1.65;
const P = (x, y, z) => [x, y, z + EYE];
const LEDGE_Z = -5 + 7 * .34 + .12;

// Every place: eye position in metres, pictures, and the things in it. `at` is a point in the same space, `r` its reach.
// kind: go | rub (take a rubbing) | dev (work something) | read | take | say
export const NODES = {
  landing: { eye: P(0, -42, 4.52), img: 'landing', out: true, name: 'The south jetty', yaw: 0, spots: [
    { kind: 'go', to: 'arch', at: [0, -28, 5.4], r: 2.2 }, { kind: 'go', to: 'jettyend', at: [.3, -47.2, 4.9], r: 1.5 }, { kind: 'rub', key: 'creed', at: [-1.75, -35.4, 5.7], r: 1.1 }] },
  square: { eye: P(-3.2, -19.2, 5.26), img: 'square', out: true, name: 'The quay', yaw: .2, spots: [
    { kind: 'go', to: 'arch', at: [0, -26.6, 5.6], r: 1.8 }, { kind: 'go', to: 'counting', at: [-13.5, -17.5, 6.5], r: 1.6, door: 1 }, { kind: 'go', to: 'belfry', at: [14.9, -16.4, 6.3], r: 1.5, door: 1 },
    { kind: 'go', to: 'terrace', at: [.6, -9.2, 5.3], r: 1.5 }, { kind: 'go', to: 'crane', at: [-11.9, -12.4, 5.3], r: 1.7 }, { kind: 'go', to: 'east', at: [20.5, -9.4, 5.3], r: 1.8 },
    { kind: 'rub', key: 'songstone', at: [-6.4, -26.6, 6.9], r: 1.4 }, { kind: 'rub', key: 'skyring', at: [1.8, -19.6, 6.4], r: 1.5 }, { kind: 'read', key: 'keeper', at: [-6.6, -22.4, 5.7], r: .75 },
    { kind: 'say', text: 'Bronze tags hang from every branch, a name scratched on each. Some are worn blank.', at: [-8.4, -21.7, 8.3], r: 1.7 }, { kind: 'say', text: 'A tree court, and a stump on crutches. Somebody still filled its jar.', at: [8.8, -21.2, 6.4], r: 1.3 },
    { kind: 'say', text: 'Warm air comes up through the grating, and a hum too low to be a sound.', at: [-5.3, -16.4, 5.3], r: .75 }] },
  terrace: { eye: P(.2, -7.6, 5.26), img: 'terrace', out: true, name: 'The tide engine', yaw: .05, spots: [
    { kind: 'go', to: 'square', at: [-3.2, -17, 5.3], r: 1.8 }, { kind: 'go', to: 'crane', at: [-12, -9.8, 5.3], r: 1.7 }, { kind: 'dev', key: 'lever', at: [3.6, -8.5, 7.0], r: .95 },
    { kind: 'rub', key: 'staff', at: [-8.5, 7.2, 2.4], r: 2.6, if: s => s.tide === 'low' },
    { kind: 'say', text: 'A measuring stone, taller than a house. Most of it is under water.', at: [-8.5, 7.2, 5.2], r: 2.1, if: s => s.tide !== 'low' },
    { kind: 'rub', key: 'greatword', at: [6, 55.4, 14.6], r: 6 },
    { kind: 'go', to: 'threshold', at: [4, 53.5, .8], r: 4.5, if: s => s.tide === 'slack', boat: 1 },
    { kind: 'say', text: s => s.tide === 'high' ? 'A great door in the far cliff. The water stands halfway up it.' : 'A great door in the far cliff. Its doorstep hangs a boat’s length above the mud.', at: [6, 55, 3], r: 5, if: s => s.tide !== 'slack' }] },
  stairs: { eye: P(-21.4, -7.9, 5.26), img: 'stairs', out: true, name: 'The top of the steps', yaw: -.1, spots: [
    { kind: 'go', to: 'crane', at: [-14.4, -10.6, 5.3], r: 1.8 }, { kind: 'go', to: 'westshore', at: [-29.8, -11.6, 6.4], r: 1.5 }, { kind: 'go', to: 'street', at: [-24.9, 12.2, -3.4], r: 2.6, if: s => s.tide === 'low' },
    { kind: 'say', text: 'The steps go down into the water. There are roofs under there.', at: [-22, -2.5, 3.2], r: 3, if: s => s.tide !== 'low' }] },
  street: { eye: P(-24.6, 7, -3.6), img: 'street', out: true, low: true, name: 'The drowned street', yaw: 0, spots: [
    { kind: 'go', to: 'stairs', at: [-22.4, 3.7, -2.3], r: 1.7 }, { kind: 'go', to: 'streetend', at: [-24.7, 17.6, -3.2], r: 1.6 }, { kind: 'rub', key: 'mural', at: [-20.3, 6.75, -1.7], r: 1.6 },
    { kind: 'rub', key: 'songwater', at: [-26.3, 1.8, -2.4], r: 1.7 }, { kind: 'rub', key: 'open', at: [-29.66, 10.2, -.9], r: .8 }, { kind: 'rub', key: 'shut', at: [-29.25, 3.5, -.9], r: .8 }, { kind: 'rub', key: 'shut', at: [-20.56, 11.2, -.9], r: .75 }] },
  east: { eye: P(21.5, -8.6, 5.26), img: 'east', out: true, name: 'Below the headland', yaw: 1.3, spots: [
    { kind: 'go', to: 'square', at: [8, -14.5, 5.3], r: 2.2 }, { kind: 'go', to: 'boatstair', at: [25.5, -11, 6.6], r: 1.4, door: 1 }, { kind: 'rub', key: 'boatdoor', at: [25.26, -8.55, 7.1], r: 1.0 },
    { kind: 'go', to: 'path', at: [24.4, -14.4, 5.3], r: 1.7 }] },
  wardendoor: { eye: P(41.6, 13.6, 16.9), img: 'wardendoor', out: true, name: 'The Warden’s house', yaw: .7, spots: [
    { kind: 'go', to: 'path', at: [36.4, -.6, 10.8], r: 1.8 }, { kind: 'go', to: 'overlook', at: [42.5, 21.6, 16.5], r: 1.6 }, { kind: 'rub', key: 'wardendoor', at: [44.2, 16.7, 19.95], r: .75 }, { kind: 'dev', key: 'clock', at: [46.16, 15.83, 18.45], r: .8 },
    { kind: 'go', to: 'study', at: [44.4, 16.9, 17.9], r: 1.1, if: s => s.flags.warden, door: 1 }, { kind: 'say', text: 'Locked. There is no keyhole, only the clock beside it.', at: [44.4, 16.9, 17.9], r: 1.0, if: s => !s.flags.warden }] },
  threshold: { eye: P(-2.6, 53.2, .14), img: 'threshold', out: true, dusk: true, name: 'The Mouth', yaw: .1, spots: [
    { kind: 'go', to: 'terrace', at: [2, 20, .3], r: 5, boat: 1 }, { kind: 'rub', key: 'mouthcreed', at: [-4.4, 55.3, 2.45], r: .95 }, { kind: 'dev', key: 'creed', at: [-4.4, 55.3, 1.2], r: .8 },
    { kind: 'go', to: 'gateroom', at: [4, 55.6, 2.4], r: 3.2, if: s => s.flags.mouth, door: 1 }, { kind: 'say', text: 'Bronze, as thick as a wall. It does not move.', at: [4, 55.6, 2.4], r: 3.2, if: s => !s.flags.mouth }] },
  counting: { eye: [0, -.75, 1.65], img: 'counting', name: 'The counting house', yaw: 0, patch: s => s.flags.crank || s.flags.chest ? ['counting_open'] : [], spots: [
    { kind: 'go', to: 'square', at: [0, -3.5, 1.4], r: 1.2, door: 1 }, { kind: 'dev', key: 'scale', at: [0, 1.75, 1.35], r: 1.05 }, { kind: 'rub', key: 'ledger', at: [-3.17, .3, 2.2], r: 1.35 },
    { kind: 'dev', key: 'chest', at: [2.7, -.3, .55], r: .8 }] },
  belfry: { eye: [0, -.55, 1.65], img: 'belfry', name: 'The belfry', yaw: 0, patch: s => s.flags.hatch ? ['belfry_open'] : [], spots: [
    { kind: 'go', to: 'square', at: [0, -2.6, 1.2], r: 1.1, door: 1 }, { kind: 'dev', key: 'hours', at: [0, 1.78, 1.52], r: .85 },
    { kind: 'go', to: 'belltop', at: [-1.55, -1.12, 3.0], r: .8, door: 1 }, { kind: 'go', to: 'undercroft', at: [1.25, .55, .05], r: .75, if: s => s.flags.hatch, door: 1 }] },
  undercroft: { eye: [0, -3.4, 1.65], img: 'undercroft', name: 'The undercroft', yaw: 0, patch: s => s.flags.gate ? ['undercroft_empty'] : [], spots: [
    { kind: 'go', to: 'belfry', at: [0, -5.9, 2.2], r: 1.3, door: 1 }, { kind: 'rub', key: 'count', at: [0, 5.4, 2.1], r: 1.9, if: s => !s.flags.gate }, { kind: 'rub', key: 'count0', at: [0, 5.4, 2.1], r: 1.9, if: s => s.flags.gate }, { kind: 'read', key: 'wall', at: [1.3, -.6, .9], r: .6 },
    { kind: 'say', text: 'A drum as long as a ship, set with pins. Behind it another, and another, as far as the lamp will reach.', at: [-4.6, 2.2, 1.8], r: 2.1 }, { kind: 'say', text: 'Small handprints in the bronze, from when it was poured. None of them is as big as yours.', at: [4.3, 2.6, 1.5], r: 1.1 }] },
  boatstair: { eye: [0, -2.2, 1.70], img: 'boatstair', name: 'The boat stair', yaw: 0, patch: s => [`boatstair_${s.tanks[0]}`, `boatstair_b${s.tanks[1]}`, `boatstair_c${s.tanks[2]}`], spots: [
    { kind: 'rub', key: 'seamark', at: [-4.12, 1.55, 1.82], r: .5 }, { kind: 'say', text: s => s.tide === 'high' ? 'A pipe as thick as your leg, straight out through the rock. It is cold, and it is pushing.' : s.tide === 'low' ? 'A pipe as thick as your leg, straight out through the rock. It is cold, and it is breathing in.' : 'A pipe as thick as your leg, straight out through the rock. Nothing in it moves.', at: [-3.85, 2.35, .62], r: .5 },
    { kind: 'go', to: 'east', at: [0, -3.3, 1.4], r: 1.2, door: 1 }, { kind: 'dev', key: 'tanks', at: [-3.4, 3.0, 1.5], r: 1.2 }, { kind: 'dev', key: 'tanks', at: [3.4, 3.0, 1.2], r: 1.1 },
    { kind: 'rub', key: 'ledgemark', at: [-1.75, 4.56, -2.45], r: .6 }, { kind: 'go', to: 'ledge', at: [0, 4.6, -1.5], r: 1.1, if: s => s.tanks[0] === L.TANKS.ledge, boat: 1 },
    { kind: 'say', text: s => s.tanks[0] < L.TANKS.ledge ? 'A doorway in the shaft wall. The boat is too low to reach it.' : 'A doorway in the shaft wall. The boat has gone past it.', at: [0, 4.6, -1.5], r: 1.0, if: s => s.tanks[0] !== L.TANKS.ledge },
    { kind: 'dev', key: 'tanks', at: [0, 2.6, -3.4], r: 1.5 }] },
  ledge: { eye: [0, 5.75, LEDGE_Z + 1.55], img: 'ledge', name: 'The founder’s door', yaw: 0, patch: s => s.flags.foundry ? ['ledge_open'] : [], spots: [
    { kind: 'go', to: 'boatstair', at: [0, 4.2, LEDGE_Z + .9], r: .9, boat: 1 }, { kind: 'rub', key: 'foundrydoor', at: [0, 7.7, LEDGE_Z + 2.64], r: .5 }, { kind: 'dev', key: 'drum5', at: [1.13, 6.6, LEDGE_Z + 1.2], r: .75 },
    { kind: 'go', to: 'foundry', at: [0, 7.75, LEDGE_Z + 1.1], r: .75, if: s => s.flags.foundry, door: 1 }, { kind: 'say', text: 'No handle. Something behind it is listening.', at: [0, 7.75, LEDGE_Z + 1.1], r: .7, if: s => !s.flags.foundry }] },
  foundry: { eye: [.25, -.35, 1.65], img: 'foundry', name: 'The foundry', yaw: .3, patch: s => s.flags.drift ? ['foundry_taken'] : [], spots: [
    { kind: 'go', to: 'ledge', at: [0, -4.1, 1.2], r: 1.1, door: 1 }, { kind: 'read', key: 'brannoch', at: [3.3, .15, .9], r: .42 }, { kind: 'take', key: 'drift', at: [3.14, -.55, .9], r: .4, if: s => !s.flags.drift },
    { kind: 'say', text: 'A trial casting. The letters stand proud of the metal. Between them, something was filed flat.', at: [.1, 4.05, 1.7], r: 1.1 }, { kind: 'say', text: 'The furnace is still warm. Someone keeps it.', at: [-2.1, 1.8, 1], r: 1 }] },
  school: { eye: [.55, -.55, 1.65], img: 'school', name: 'The schoolroom', yaw: 0, patch: s => s.flags.reading ? ['school_open'] : [], spots: [
    { kind: 'go', to: 'streetend', at: [0, -3.3, 1.4], r: 1.2, door: 1 }, { kind: 'rub', key: 'primer', at: [-1.2, 3.1, 2.05], r: 1.35 }, { kind: 'rub', key: 'reading', at: [2.2, 3.05, 3.0], r: .75 },
    { kind: 'dev', key: 'reading', at: [3.5, 1.5, 1.45], r: .75 }, { kind: 'go', to: 'reading', at: [2.2, 3.2, 1.15], r: .95, if: s => s.flags.reading, door: 1 }, { kind: 'say', text: 'It will not open. Three rings are set in the wall beside it.', at: [2.2, 3.2, 1.15], r: .9, if: s => !s.flags.reading }] },
  reading: { eye: [0, -.55, 1.65], img: 'reading', name: 'The reading room', yaw: 0, spots: [
    { kind: 'go', to: 'school', at: [0, -2.9, 1.2], r: 1.1, door: 1 }, { kind: 'rub', key: 'almanac', at: [0, 2.72, 1.8], r: 1.2 }, { kind: 'read', key: 'ilfra', at: [1.1, .85, .85], r: .5 }, { kind: 'read', key: 'office', at: [2.35, -.75, 1.35], r: .7 }] },
  study: { eye: [0, -.25, 1.65], img: 'study', name: 'The Warden’s study', yaw: -1.1, spots: [
    { kind: 'go', to: 'wardendoor', at: [2.62, -2.62, 1.2], r: 1, door: 1 }, { kind: 'read', key: 'marrec', at: [-2.08, .97, .85], r: .5 }, { kind: 'rub', key: 'songbronze', at: [2.55, -.95, 1.2], r: .75 }, { kind: 'read', key: 'chart', at: [-2.12, 2.93, 1.52], r: .7 },
    { kind: 'say', text: 'Somebody has tried to write it again and again, and cut it out each time.', at: [1.64, 3.09, 2.3], r: 1 }, { kind: 'say', text: 'A model of the moon and the water. It has been stopped halfway between.', at: [-.2, 1.2, 1.4], r: .55 }] },
  // ---- places that ask for nothing
  jettyend: { eye: P(.35, -48.4, 4.58), img: 'jettyend', out: true, name: 'The end of the jetty', yaw: 3.0, spots: [
    { kind: 'go', to: 'landing', at: [0, -41, 4.9], r: 1.7 }, { kind: 'go', to: 'sland', at: [4.3, -48.85, 4.5], r: 1.9, if: s => s.flags.pin && s.tide === 'high', boat: 1 },
    { kind: 'say', text: s => s.flags.pin ? 'The oar pin fits. But the boat hangs in the air, a long way above the mud.' : 'A boat slung over the water, oars and all. One of the pins that an oar turns on has gone, and it will not row without it.', at: [4.3, -48.85, 4.5], r: 1.9, if: s => !(s.flags.pin && s.tide === 'high') },
    { kind: 'say', text: 'There is a rock to the south, with a tower on it. No smoke.', at: [40, -330, 18], r: 22 }] },
  arch: { eye: P(0, -27.3, 5.26), img: 'arch', out: true, name: 'The quay gate', yaw: 0, spots: [
    { kind: 'go', to: 'landing', at: [0, -34, 4.9], r: 1.8 }, { kind: 'go', to: 'square', at: [-1.8, -21.6, 5.4], r: 1.8 }, { kind: 'say', text: 'Boats and people, scratched small, one over another. It is what you do with your hands while you wait.', at: [-1.33, -27.4, 6.4], r: .7 }] },
  crane: { eye: P(-13.2, -11.2, 5.26), img: 'crane', out: true, name: 'The crane', yaw: .4, spots: [
    { kind: 'go', to: 'square', at: [-7.4, -16.2, 5.4], r: 1.8 }, { kind: 'go', to: 'terrace', at: [-3.4, -8.2, 5.4], r: 1.8 }, { kind: 'go', to: 'stairs', at: [-19.6, -8.6, 5.4], r: 1.8 }] },
  belltop: { eye: P(17.55, -13.95, 15.04), img: 'belltop', out: true, name: 'The bells', yaw: -.3, spots: [
    { kind: 'go', to: 'belfry', at: [17.8, -16.5, 15.5], r: .8, door: 1 }, { kind: 'say', text: 'The larger one hangs lower. Its lip is worn bright on one side only.', at: [16.87, -15.44, 16.7], r: .9 }] },
  path: { eye: P(35.4, -2.04, 9.08), img: 'path', out: true, name: 'The headland steps', yaw: -1.2, spots: [
    { kind: 'go', to: 'east', at: [30.3, -4.0, 8.9], r: 1.3 }, { kind: 'go', to: 'wardendoor', at: [39.6, 4.2, 12.2], r: 1.8 }] },
  overlook: { eye: P(43.4, 26.6, 16.17), img: 'overlook', out: true, name: 'The three seats', yaw: -1.2, spots: [
    { kind: 'go', to: 'wardendoor', at: [41.1, 20.6, 16.3], r: 1.4 }, { kind: 'say', text: 'Three stone seats, facing the great door. Only the middle one is worn.', at: [41.6, 26.6, 15.4], r: 1.3 }, { kind: 'say', text: 'A harp for the wind. It is not quite in tune with the bells.', at: [43.7, 29.3, 15.2], r: 1.3 }] },
  westshore: { eye: P(-33.4, -17.2, 7.3), img: 'westshore', out: true, name: 'The boat graves', yaw: 2.6, spots: [
    { kind: 'go', to: 'stairs', at: [-29.3, -11.8, 6.8], r: 1.6 }, { kind: 'say', text: 'Half a boat, stood on its end in the grass. A small notch is cut in the edge for each year at sea.', at: [-36.95, -16.0, 9.3], r: .75 }, { kind: 'say', text: 'A shorter one. Three notches. Somebody still brings flowers.', at: [-36.1, -19.25, 8.0], r: .7 }, { kind: 'say', text: 'Seven bronze hoops, each as tall as a house, going down into the hill. Nobody seems to have thought them worth a word.', at: [-24, -42, 8], r: 7 }] },
  streetend: { eye: P(-24.4, 18.6, -3.56), img: 'streetend', out: true, low: true, name: 'The foot of the street', yaw: 0, spots: [
    { kind: 'go', to: 'street', at: [-24.6, 11, -3.2], r: 1.7 }, { kind: 'go', to: 'school', at: [-25, 23.4, -2.3], r: 1.7, door: 1 }, { kind: 'go', to: 'seabed', at: [-18.5, 22.4, -3.6], r: 1.5 }] },
  seabed: { eye: P(-11.5, 14.0, -4.92), img: 'seabed', out: true, low: true, name: 'The sea floor', yaw: .5, spots: [
    { kind: 'go', to: 'streetend', at: [-15.0, 14.5, -4.2], r: 1.4 }, { kind: 'go', to: 'doorfoot', at: [-3.4, 26.6, -4.6], r: 2 },
    { kind: 'take', key: 'pin', say: 'A wrecked boat, on its side. You work one of its oar pins loose. Bronze, and hardly worn.', at: [-13.9, 11.3, -3.8], r: 1.2, if: s => !s.flags.pin }, { kind: 'say', text: 'She will not float again. Three pins left.', at: [-13.9, 11.3, -3.8], r: 1.1, if: s => s.flags.pin }] },
  doorfoot: { eye: P(5.0, 41.0, -5.37), img: 'doorfoot', out: true, low: true, name: 'Below the great door', yaw: 0, spots: [
    { kind: 'go', to: 'seabed', at: [-2.8, 29, -4.7], r: 2 }, { kind: 'say', text: 'The doorstep is far over your head. Whoever built this did not mean it to be reached from here.', at: [6, 54.5, .2], r: 4.5 }] },
  // ---- Strake
  sland: { eye: P(25.6, -314.6, 4.88), img: 'sland', out: true, name: 'The landing on Strake', yaw: 3.0, spots: [
    { kind: 'go', to: 'jettyend', at: [29.3, -316.4, 5.45], r: 1.3, boat: 1 }, { kind: 'go', to: 'scamp', at: [26.6, -321.6, 6.8], r: 1.6 }, { kind: 'rub', key: 'strakemark', at: [29.4, -319.0, 5.35], r: .9 }] },
  scamp: { eye: P(27.6, -327.4, 8.36), img: 'scamp', out: true, name: 'The winter camp', yaw: 3.0, spots: [
    { kind: 'go', to: 'sland', at: [27, -320.6, 7.8], r: 1.5 }, { kind: 'go', to: 'scourt', at: [34.0, -331.7, 8.4], r: 1.2 }, { kind: 'go', to: 'sbeach', at: [21.6, -334.2, 8.2], r: 1.5 }, { kind: 'rub', key: 'campstone', at: [31.8, -328.5, 9.35], r: .95 }, { kind: 'read', key: 'winter', at: [30.4, -331.6, 8.95], r: .55 },
    { kind: 'say', text: 'A hearth, long cold. Somebody has laid the next fire and not lit it.', at: [27, -330.6, 8.8], r: .9 }] },
  scourt: { eye: P(39.4, -333.2, 10.66), img: 'scourt', out: true, name: 'The young tree', yaw: 2.6, spots: [
    { kind: 'go', to: 'scamp', at: [29.2, -330.5, 8.7], r: 1.6 }, { kind: 'go', to: 'spath', at: [43.6, -330.8, 11.7], r: 1.1 }, { kind: 'read', key: 'ossel2', at: [43.4, -333.5, 11.15], r: .6 },
    { kind: 'take', key: 'watered', say: 'You carry a jar to the tree and pour it slowly round the roots. The ground drinks it at once.', at: [40.3, -333.6, 11.0], r: .8, if: s => !s.flags.watered }, { kind: 'say', text: 'Wet earth. It smells like a garden.', at: [41.5, -335.5, 11.2], r: 1.1, if: s => s.flags.watered }] },
  spath: { eye: P(48.6, -327.8, 17.05), img: 'spath', out: true, name: 'The climb', yaw: 1.4, spots: [
    { kind: 'go', to: 'scourt', at: [25.0, -330.5, 8.4], r: 2.6 }, { kind: 'go', to: 'shead', at: [50.25, -327.7, 18.95], r: .45 }] },
  shead: { eye: P(57.4, -329.8, 23.66), img: 'shead', out: true, name: 'The gauge house', yaw: 1.57, spots: [
    { kind: 'go', to: 'spath', at: [54.0, -328.35, 23.55], r: .95 }, { kind: 'go', to: 'gaugeroom', at: [60.2, -329.5, 25.4], r: 1.3, door: 1 }, { kind: 'rub', key: 'gaugedoor', at: [60.0, -329.5, 27.85], r: .85 },
    { kind: 'say', text: 'Bronze marks, one above another, up the outside of the wall. The gaps between them get smaller.', at: [60.6, -331.0, 29.6], r: 1.1 }] },
  sbeach: { eye: P(10.6, -339.4, 4.93), img: 'sbeach', out: true, name: 'The shingle', yaw: -2.2, spots: [
    { kind: 'go', to: 'scamp', at: [16.75, -337.15, 6.1], r: 1.1 }, { kind: 'say', text: 'A great bronze float, as big as a cart. Its chain goes down into the stones and does not come up again.', at: [5.8, -336.4, 5.8], r: 1.4 }] },
  gaugeroom: { eye: [.05, -2.05, 1.65], img: 'gaugeroom', name: 'Inside the gauge house', yaw: 0, patch: s => s.flags.gauge ? ['gaugeroom_open'] : [], spots: [
    { kind: 'go', to: 'shead', at: [0, -3.5, 1.4], r: 1.2, door: 1 }, { kind: 'rub', key: 'gaugetable', at: [-2.36, 1.66, 2.1], r: 1.3 }, { kind: 'read', key: 'gaugebook', at: [-1.95, -1.35, .9], r: .5 },
    { kind: 'dev', key: 'gauge', at: [.12, 3.0, 2.4], r: 1.0 }, { kind: 'dev', key: 'gauge', at: [1.3, 2.4, 1.15], r: .55 },
    { kind: 'go', to: 'scrown', at: [2.2, .75, 1.7], r: 1.0, if: s => s.flags.gauge, door: 1 }, { kind: 'say', text: 'A ladder, behind bars. The bars run down into the same stone as the bronze plate.', at: [2.2, .75, 1.7], r: 1.0, if: s => !s.flags.gauge },
    { kind: 'say', text: 'Two chains go down into the dark. Far below, something very large is floating.', at: [0, .4, .5], r: .9 }] },
  scrown: { eye: P(62.4, -329.5, 37.15), img: 'scrown', out: true, name: 'The lamp', yaw: -.2, face: -.2, spots: [
    { kind: 'go', to: 'gaugeroom', at: [64.55, -331.0, 37.22], r: .62 }, { kind: 'read', key: 'crown', at: [62.3, -331.5, 37.65], r: .6 }, { kind: 'say', text: 'Thole, all of it, small enough to cover with your thumb.', at: [0, 10, 14], r: 30 }] },
  gateroom: { eye: [0, -3.3, 1.75], img: s => s.flags.gate ? 'gateroom_open' : 'gateroom', dusk: true, name: 'Inside the Mouth', yaw: 0, spots: [
    { kind: 'go', to: 'threshold', at: [0, -5.9, 1.8], r: 3, door: 1 }, { kind: 'dev', key: 'drum8', at: [0, -1.75, 1.3], r: .95, if: s => !s.flags.gate }, { kind: 'go', to: 'ending', at: [0, 14, 1.9], r: 3.6, if: s => s.flags.gate }] },
  ending: { eye: [4.7, 1, 1.75], img: 'ending', dusk: true, name: 'The far side', yaw: 0, spots: [
    { kind: 'go', to: 'gateroom', at: [0, -4, 2], r: 3 }, { kind: 'read', key: 'last', at: [4.4, 3.2, .6], r: .6 }] },
};
export const picture = (s, id) => { const n = NODES[id], b = typeof n.img === 'function' ? n.img(s) : n.img; return !n.out ? b : b + (s.tide === 'slack' || n.dusk ? '_dusk' : '_day'); };
// A place without its picture yet is stepped over: its neighbours are joined directly, and it opens by itself once the picture is there.
let built = () => true; export const setBuilt = f => { built = f; }, isBuilt = (s, id) => built(s, id);
export const spots = s => NODES[s.node].spots.filter(p => !p.if || p.if(s)).flatMap((p, _, all) => {
  if (p.kind !== 'go' || built(s, p.to)) return [p];
  const on = NODES[p.to].spots.find(q => q.kind === 'go' && q.to !== s.node && !q.boat && !all.some(o => o.to === q.to) && built(s, q.to) && (!q.if || q.if(s)));
  return on ? [{ ...p, to: on.to }] : [];
});
export const canGo = (s, to) => spots(s).some(p => p.kind === 'go' && p.to === to);
export function go(s, to) { if (!canGo(s, to)) throw new Error(`no way from ${s.node} to ${to}`); s.from = s.node; s.node = to; return s; }
export const nearDev = (s, key) => spots(s).some(p => p.kind === 'dev' && p.key === key);

// ---- working things. Each returns what happened, for sound and pictures.
export const SCALE_ITEMS = ['small', 'medium', 'large', 'pebble', 'jar', 'sack', 'crate', 'fish', 'anchor'];
export function weigh(s, k, side) { if (side) s.scale[k] = side; else delete s.scale[k]; return tilt(s); }
export const pan = (s, side) => SCALE_ITEMS.filter(k => s.scale[k] === side);
export const tilt = s => L.tilt(pan(s, 'l'), pan(s, 'r'));

export function slide(s, i, v) { if (s.flags.chest) return 'open'; s.chest[i] = v; if (L.same(s.chest, L.CHEST)) { s.flags.chest = s.flags.crank = true; return 'solved'; } return 'moved'; }
export function lever(s, pos) {
  if (!s.flags.crank) return 'nocrank';
  if (!s.flags.fitted) { s.flags.fitted = true; return 'fitted'; }
  if (pos === 'mid') {
    if (s.flags.plug) { if (s.tide === 'slack') return 'same'; s.tide = 'slack'; return 'slack'; }
    if (s.flags.drift) { s.flags.plug = true; return 'cleared'; }
    return 'plugged';
  }
  const t = pos === 'up' ? 'high' : 'low'; if (s.tide === t) return 'same'; s.tide = t; s.tanks[1] = L.seaTank(t, s.tanks[1]); return t;
}
const composed = { reading: L.READING, creed: L.CREED };
export function stone(s, which, i, root, pos) {
  const f = which === 'reading' ? 'reading' : 'mouth'; if (s.flags[f]) return 'open';
  s[which][i] = [root, pos]; if (s[which].every(Boolean) && L.same(s[which], composed[which])) { s.flags[f] = true; return 'solved'; } return 'moved';
}
export function pour(s, i, j) { const n = L.pour(s.tanks, i, j, s.tide), moved = n.join() !== s.tanks.join(); s.tanks = n; return !moved ? s.tide === 'slack' && (i === 1 || j === 1) ? 'still' : 'none' : n[0] === L.TANKS.ledge ? 'level' : i === 1 ? 'refilled' : j === 1 ? 'drained' : 'moved'; }
export function pin(s, which, i, v) { s[which][i] = s[which][i] === v ? 0 : v; }
export function crank(s, which) {
  if (which === 'drum5') { if (L.same(s.drum5, L.BELL)) { const first = !s.flags.foundry; s.flags.foundry = true; return first ? 'solved' : 'open'; } return 'no'; }
  if (L.songOk(s.drum8)) { s.flags.gate = true; return 'solved'; } return 'no';
}
export function hands(s, a, b) { s.clock = [a, b]; if (!s.flags.warden && L.same(s.clock, L.CLOCK)) { s.flags.warden = true; return 'solved'; } return 'moved'; }
export function cord(s) { if (s.hour === 0 && !s.flags.hatch) { s.flags.hatch = true; return 'solved'; } return s.hour === 0 ? 'open' : 'rung'; }
export function mark(s, i, v) { if (s.flags.gauge) return 'open'; s.gauge[i] = v; return 'moved'; }
export function strike(s) { if (s.flags.gauge) return 'open'; if (L.same(s.gauge, L.NINTH)) { s.flags.gauge = true; return 'solved'; } return 'no'; }
export function take(s, k) { s.flags[k] = true; return k; }
export function rub(s, key, inscr) {
  if (!s.rub.includes(key)) s.rub.push(key);
  for (const it of inscr?.items || []) if (it[0] === 'g') { const g = it[1] + '.' + it[2]; if (!s.glyphs.includes(g)) s.glyphs.push(g); }
}
export function read(s, key) { if (!s.papers.includes(key)) s.papers.push(key); }
