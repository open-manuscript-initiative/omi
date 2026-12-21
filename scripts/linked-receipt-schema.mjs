import Ajv2020 from 'ajv/dist/2020.js';
import schema from '../static/schemas/linked-project-readback-0.1.schema.json' with { type: 'json' };

export default new Ajv2020({ strict: true, ownProperties: true }).compile(schema);
