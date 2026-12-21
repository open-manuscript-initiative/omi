import Ajv2020 from 'ajv/dist/2020.js';
import schema from '../static/schemas/graph-review-checkpoint-0.1.schema.json' with { type: 'json' };

// The offline HTML build precompiles this same schema under its no-eval CSP.
export default new Ajv2020({ strict: true, ownProperties: true }).compile(schema);
