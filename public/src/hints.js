import { isBuilt } from './game.js';
// Given only when the player asks, one step at a time. SPOILERS.
const STRAKE = ['sland', 'scamp', 'scourt', 'spath', 'shead', 'sbeach', 'gaugeroom', 'scrown'];
const gauge = ['The house at the top of the rock keeps a table of the sea, one line for every forty Wardens. The ninth line has never been set.',
  'The mark at the head of the column says which water to measure. It has been cut out, but you have met that hole before. The pointer has rubbed the bronze bright as far as it ever travels.',
  'The still level lies halfway between the highest and the lowest that the water comes, as it does on the measuring stone at Thole. Set it the way the table is written, smallest place first.'];
const H = [
  ['gauge', s => STRAKE.includes(s.node) && !s.flags.gauge, gauge],
  ['pin', s => s.node === 'jettyend' && !s.flags.pin, ['The boat wants a pin for its oar. Boats have been lost here before.', 'When the sea is out you can walk where they lie, beyond the foot of the drowned street.']],
  ['chest', s => !s.flags.chest, ['The chest in the counting house wants two weights, one row for each. It shows you whose.',
    'Every tag says how its goods are weighed: which of the three weights are used, smallest first, and on which side. Balance the goods that have tags and compare.',
    'One thing is heavier than all three weights together, so let some tagged goods help on the other pan. Its row needs a fourth mark. See what the crate’s tag does with its fourth, and how much bigger each weight is than the last.']],
  ['engine', s => s.tide === 'high' && !s.flags.sawlow, ['The crank fits the engine under the green dome on the quay.', 'Move the lever to the mark that hangs below its line.']],
  ['reading', s => !s.flags.reading, ['The schoolroom at the end of the drowned street has a locked inner door. The three pictures above it are the three words it wants.',
    'A sign can stand above its line, hang below it, or go across. The teacher’s wall shows what going across does to the shape and to the meaning.',
    'You will not find all three words written anywhere. Take the sign you know, and join its two halves.']],
  ['boat', s => !s.flags.foundry && s.tanks[0] !== 7, ['Behind the low door below the headland, a boat waits in a shaft. The mark beside the doorway says how high it has to float.',
    'The tall tank has the sea behind it. Watch what it does when you draw from it, then come back when the tide has turned and watch again.', 'No single tide will do it. Bring the shaft up at one, with a little left over in the short tank, and let it down at the other.']],
  ['drum', s => !s.flags.foundry, ['The picture over the founder’s door is a sum. The door wants the answer, rung.',
    'The counting house wall has the founder’s account: what was given and what was taken back. The first two rows show how the third column is worked out.', 'Above the line rings high, below rings low, smallest place first. Where the number has a gap, let the beat pass.']],
  ['clock', s => !s.flags.warden, ['The number over the Warden’s door is a day. The clock has a hand for the flood and a hand for the ebb.',
    'The tide table in the reading room stops too soon, but each day moves on by the same step.', 'After the last hour of the clock comes the first. Watch the ebb column where it runs out of hours.']],
  ['lead', s => !s.flags.plug, ['The tide engine has three notches. One has been filled in.', 'The man who poured the lead kept the tool that takes it out. His bench is behind the founder’s door.']],
  ['slack', s => s.tide !== 'slack' && !s.flags.mouth, ['The doorstep of the great door is too deep at flood and too high at ebb.', 'Put the engine’s lever where nobody has been able to put it for years.']],
  ['creed', s => !s.flags.mouth, ['The creed has three lines, and every copy has lost the third.', 'Read the first two lines downwards as well as across. What would each column’s third word be?', 'Two of the words you have seen elsewhere. The first you have not, but look back across the still water at the door itself.']],
  ['song', s => !s.flags.gate, ['The gate’s song was kept three times, in stone, in bronze and in water, each under the sign for open. One is on the quay, one in the drowned street, one in the Warden’s study.', 'Every copy was spoiled, but Brannoch noticed something about how. The Office on the reading room wall says what to do when copies differ.', 'Lay the three side by side and take each beat in turn. Where two agree, believe them. A beat that is a hollow is a beat too.']],
  ['strake', s => !s.flags.gauge && isBuilt({ ...s, tide: 'high' }, 'sland'), ['There is more to find, though nothing that you need. There is another rock, to the south.', 'The boat at the end of the jetty needs a pin for its oar, and enough water under it.', gauge[0]]],
  ['under', s => !s.flags.hatch, ['There is more to find, though nothing that you need.', 'Brannoch’s notebook speaks of an hour the ringers never struck, and the Warden’s journal of something under the bell tower.', 'Turn the belfry dial to the place where its mark was hacked away, and pull the cord as they did.']],
];
export function hint(s) { const h = H.find(x => x[1](s)); return h ? { key: h[0], steps: h[2] } : null; }
