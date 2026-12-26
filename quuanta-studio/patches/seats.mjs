// Places people sit or lie in, staged the way a cut-out cartoon does it: you look at people from the front, and something in
// front of them (a dashboard, a blanket, the side of a bath) covers their legs.
// use: the asset. seats: [sideways, depth, lift] in the order of "people". sit: legs drawn forward. width: how much to show.
const car = { use: 'car-cab', width: 2.75, clear: 1.7, where: ['city-street', 'nairobi-street', 'neighbourhood-street', 'desert-town', 'fuel-stop', 'village', 'farm', 'harbour', 'airport', 'building-site'], seats: [[-0.47, 0, 0.24], [0.47, 0, 0.22], [0, -0.62, 0.34], [-0.62, -0.63, 0.34], [0.62, -0.64, 0.34]], idle: ['driving', 'ridealong'] };
export const SEATS = {
  car, taxi: { ...car, props: { color: '#E8602C', taxi: true } },
  bed: { use: 'double-bed', off: 'hat', where: ['bedroom', 'hospital-ward'], width: 2.5, clear: 1.6, seats: [[-0.47, 0, 0.2], [0.47, 0, 0.2]] },
  bath: { use: 'bathtub', off: 'clothes', where: ['bathroom'], width: 2.1, clear: 1.2, seats: [[0, 0, 0.12], [0.55, 0.01, 0.12]] },
  sofa: { use: 'sofa', width: 2.6, clear: 1.4, sit: true, seats: [[-0.5, 0.47, 0.27], [0.5, 0.47, 0.27], [0, 0.46, 0.27]] },
  bench: { use: 'bench', width: 2.4, clear: 1.2, sit: true, seats: [[-0.42, 0.3, 0.2], [0.42, 0.3, 0.2]] },
  desk: { use: 'school-desk', width: 2.2, clear: 1.2, sit: true, seats: [[0, -0.35, 0.22], [-0.45, -0.35, 0.22], [0.45, -0.35, 0.22]], idle: ['markbooks'] },
};

// What can stand close to the lens, out of focus, when the script does not say. The first ones a place already has are used.
export const NEAR = ['acacia-tree', 'palm-tree', 'pot-plant', 'bush', 'floor-lamp', 'grass-tuft', 'produce-crate', 'shop-trolley', 'plastic-chair', 'street-lamp', 'road-sign', 'pole-fence', 'oil-drum', 'bollard', 'brick-stack', 'drip-stand', 'office-chair', 'school-chair', 'washing-line'];
/** Bumps the camera when one of these happens. */
export const JOLT = ['hit', 'knockout', 'fall', 'blown', 'slammed', 'swerve', 'trip'];
