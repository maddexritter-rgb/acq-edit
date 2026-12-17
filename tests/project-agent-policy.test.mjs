import test from 'node:test';
import assert from 'node:assert/strict';
import {mkdtemp,readFile,readdir,readlink,rm} from 'node:fs/promises';
import os from 'node:os';
import path from 'node:path';
import {createProject} from '../dist/projects.js';

test('new editing projects expose five skills and use FilmCraft',async t=>{
 const root=await mkdtemp(path.join(os.tmpdir(),'acq-project-policy-'));
 t.after(()=>rm(root,{recursive:true,force:true}));
 const project=await createProject({addProject(){}},root,'Test','filmcraft','codex');
 for(const agent of ['.agents','.claude']){
  const folder=path.join(project.root,agent,'skills');
  assert.deepEqual((await readdir(folder)).sort(),['edit','assembly-design','horizontal-to-vertical','caption-clips','music'].sort());
  assert((await readlink(path.join(folder,'edit'))).endsWith('/.local/skills/edit'));
 }
 const instructions=await readFile(path.join(project.root,'AGENTS.md'),'utf8');
 assert(instructions.includes('Use FilmCraft only'));
 assert.doesNotMatch(instructions,/premiere|monday|frameio/i);
 await assert.rejects(createProject({addProject(){}},root,'Test','premiere','codex'),/FilmCraft/);
});

test('legacy projects stay stored and cannot start a FilmCraft edit',async t=>{
 const {Store}=await import('../dist/store.js');
 const store=new Store(':memory:','filmcraft');
 t.after(()=>store.close());
 store.addProject({id:'old',backend:'premiere',root:'/legacy',title:'Previous project',agent:'codex',createdAt:''});
 assert.deepEqual(store.projects(),[]);
 assert.throws(()=>store.enqueueBuild('old','edit'),/different editor/);
 assert.equal(store.db.prepare('SELECT count(*) AS n FROM projects').get().n,1);
});
