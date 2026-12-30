// Do the hand-written types of fish-audio (TypeScript) have every field of the published API spec? Reads files only.
// node drift.mjs <fish-audio-typescript folder> <openapi.json>
import { readFileSync } from 'node:fs';
import { join, resolve } from 'node:path';
const [root, specFile] = process.argv.slice(2).map(p => resolve(p));
// The property names of one interface, at the top level only. Comments are dropped first.
export function fields(source, name) {
  const code = source.replace(/\/\*[\s\S]*?\*\//g, '').replace(/\/\/.*$/gm, ''), start = code.search(new RegExp(`interface ${name}\\b`));
  if (start < 0) throw new Error(`no interface ${name}`);
  const out = []; let depth = 0;
  for (const line of code.slice(start).split('\n')) {
    const m = depth === 1 && line.match(/^\s*(?:readonly\s+)?["']?(\w+)["']?\??\s*:/); if (m) out.push(m[1]);
    for (const c of line) depth += c === '{' ? 1 : c === '}' ? -1 : 0;
    if (depth === 0 && line.includes('}')) break;
  }
  return out;
}
const spec = JSON.parse(readFileSync(specFile, 'utf8'));
const deref = s => { while (s?.$ref) s = s.$ref.split('/').slice(1).reduce((o, k) => o[k], spec); return s; };
const R = 'src/api/resources/';
const body = (p, m) => Object.values(spec.paths[p][m].requestBody.content)[0].schema, reply = (p, m) => (spec.paths[p][m].responses['200'] ?? spec.paths[p][m].responses['201']).content['application/json'].schema;
const query = p => ({ properties: Object.fromEntries(spec.paths[p].get.parameters.map(deref).filter(q => q.in === 'query').map(q => [q.name, q.schema])) });
const MAP = [
  ['TTSRequest', R + 'textToSpeech/requests/TTSRequest.ts', body('/v1/tts', 'post')],
  ['STTRequest', R + 'speechToText/requests/STTRequest.ts', body('/v1/asr', 'post')],
  ['STTResponse', R + 'speechToText/types/STTResponse.ts', reply('/v1/asr', 'post')],
  ['ModelEntity', R + 'voices/types/ModelEntity.ts', reply('/model/{id}', 'get')],
  ['ModelListRequest', R + 'voices/requests/ModelListRequest.ts', query('/model')],
  ['ModelListResponse', R + 'voices/types/ModelListResponse.ts', reply('/model', 'get')],
  ['ModelCreateRequest', R + 'voices/ivc/requests/ModelCreateRequest.ts', body('/model', 'post')],
  ['UpdateModelRequest', R + 'voices/requests/UpdateModelRequest.ts', body('/model/{id}', 'patch')],
  ['PackageResponse', R + 'user/types/PackageResponse.ts', reply('/wallet/{user_id}/package', 'get')],
  ['APICreditResponse', R + 'user/types/APICreditResponse.ts', reply('/wallet/{user_id}/api-credit', 'get')],
];
let missing = 0, clean = 0;
for (const [name, file, schema] of MAP) {
  const have = new Set(fields(readFileSync(join(root, file), 'utf8'), name));
  const want = Object.keys(deref(schema).properties), gone = want.filter(k => !have.has(k)), extra = [...have].filter(k => !want.includes(k));
  missing += gone.length; clean += !gone.length;
  console.log(`${gone.length ? 'DRIFT' : 'ok   '} ${name}: ${want.length - gone.length} of ${want.length} fields${gone.length ? '; missing ' + gone.join(', ') : ''}${extra.length ? '; only here ' + extra.join(', ') : ''}`);
}
console.log(`${clean} of ${MAP.length} types match, ${missing} fields missing`);
process.exitCode = missing ? 1 : 0;
