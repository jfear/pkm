---
status: evergreen
tags: [moc, rust]
updated: 2026-12-31
---

# MOC: Rust idioms — Map of Content

> TL;DR: atomic, compile-verified Rust idiom notes built by the [[rust-idioms]]
> project; one link per written note, grouped by the decision you are making,
> not by the wave that produced it.

Every note here follows [[rust-idioms-recipe]]: an imperative rule, a
`Use when / avoid when` payload, and a good/bad example pair verified against a
stable toolchain. All five writing waves are complete: every kept row of
[[rust-idioms-ledger]] is a note here (the 73 cut rows stay recorded there with
their reasons).

## Propagating errors

- [[propagate-errors-with-question-mark]] — let `?` convert and propagate; keep
  `match` for the calls whose errors you actually handle
- [[convert-foreign-errors-early]] — convert on the line that produces the
  foreign error, while its context is still in scope
- [[return-consumed-argument-in-error]] — a fallible `fn` that moves an argument
  hands it back inside `Err` so the caller can retry
- [[collect-first-error]] — collect to `Result<Vec<T>, E>`; it short-circuits at
  the first `Err` for you

## Designing error types

- [[avoid-stringly-typed-errors]] — `String` and `()` are not error types; every
  failure mode gets a variant
- [[domain-error-enum-per-crate]] — one crate-wide error enum is the public
  failure vocabulary
- [[concrete-error-types-not-erased]] — libraries name a concrete enum; erase to
  a trait object only at the binary root or where an API already returns trait
  objects *(contested; note shows both positions)*
- [[error-types-implement-error-send-sync]] — implement `Error` + `Display`,
  keep `Send + Sync`, never override `description()`
- [[error-source-field]] — wrap causes in a field named `source`; hide
  dependency types behind an opaque `Internal`
- [[error-message-style]] — `Display` text: lowercase, verb-first, no trailing
  punctuation — your message may join someone else's line
- [[error-result-at-root]] — declare `Error` and its `Result<T>` alias once, at
  the crate root
- [[destructors-never-fail-or-block]] — `Drop` logs and swallows; expose a
  `close()` that returns `Result`

## Panic policy

- [[panic-only-unrecoverable]] — a panic means the programmer is wrong, never
  the input *(contested; binaries and demos get carve-outs)*
- [[unwrap-in-tiny-scopes]] — `unwrap()` only where you can see the guarantee
  from the call site; elsewhere `expect` with a reason *(contested; note shows
  both positions)*

## Control flow around `Result`

- [[early-returns]] — guard clauses return early; throw with `return Err(err)`,
  never `Err(err)?`
- [[match-over-if-let-else]] — when both branches do work, `match` names every
  case; `if let … else` hides the wildcard
- [[return-ok-unit-explicitly]] — end `Result<()>` fns with `Ok(())`; write
  do-nothing arms as `{}`

## When the borrow checker complains

- [[avoid-clone-to-satisfy-borrow-checker]] — a clone that silences a borrow
  error forks meaning; restructure the borrows instead
- [[use-mem-take-to-move-out-of-borrow]] — `mem::take`/`mem::replace` move an
  owned value out through a `&mut`; no clone-and-overwrite
- [[phase-split-read-write-borrows]] — split a method into read-then-write
  phases instead of fighting the checker inside one body
- [[split-large-structs-for-independent-borrows]] — compose sub-structs so
  helpers borrow only the part they touch
- [[no-self-referential-structs]] — store offsets or owned data; a struct
  borrowing its own field is rejected by design

## Borrowed views and `Deref`

- [[reserve-deref-for-smart-pointers]] — `Deref` is for smart pointers, not
  pseudo-inheritance or coercion tricks
- [[implement-deref-to-expose-borrowed-view]] — an owning collection derefs to
  its borrowed view: `Vec<T>`→`[T]`, `String`→`str`
- [[freeze-ownership-with-deref-only-newtype]] — wrap a finalized value in a
  `Deref`-only newtype (one-field wrapper struct) so callers read it but cannot
  mutate it

## Types that carry meaning

- [[use-newtype-to-distinguish-same-shaped-values]] — confusing two same-typed
  values would be a bug: wrap them, don't alias them
- [[validate-newtypes-at-construction]] — parse, don't validate: constructors
  return `Result`, invariants hold thereafter
- [[box-recursive-types]] — box the recursive edge; a type cannot embed itself
- [[keep-sum-types-within-one-domain]] — one enum, one family of choices; a
  god-enum makes every `match` know everything

## Where mutability lives

- [[scope-mut-to-construction]] — `let mut` for building, immutable for living
- [[shadow-mut-as-immutable-after-setup]] — once setup is done, `let x = x;`
  locks the value down
- [[shadowing-discipline]] — shadow at most once, same concept, never type
  ping-pong
- [[show-mutation-in-self-receiver]] — `&mut self` promises change, `&self`
  promises none
- [[rebind-to-control-closure-capture]] — rebind at the call site to choose move
  vs clone vs borrow into a closure
- [[move-closures-when-capturing-ownership]] — a closure that outlives or
  consumes what it captures needs `move`

## Shared mutability and globals

- [[prefer-mut-plumbing-over-rc-refcell]] — thread `&mut` explicitly;
  `Rc<RefCell<T>>` trades compile-time checks for runtime panics *(contested;
  note shows both positions)*
- [[wrap-shared-mutability-at-boundary]] — expose a newtype over `Mutex`, not
  raw `Arc<Mutex<_>>` fields
- [[cell-replace-to-mutate-behind-shared-ref]] — `Cell::replace`/`take` swap
  non-`Copy` fields through a shared reference
- [[break-rc-cycles-with-weak]] — back-references `upgrade()` from `Weak`;
  child-pointing-up is a leak
- [[lazy-init-globals-with-once-lock]] — `OnceCell`/`OnceLock` for lazy init
  (plus `Mutex` when shared), never `static mut`
- [[avoid-global-mutable-state]] — thread config and state through arguments;
  Singleton globals are hidden coupling
- [[intern-shared-immutable-state-with-rc]] — share bulk immutable data behind
  an `Rc` cache (Flyweight) instead of copying per instance

## Resource and view lifetimes

- [[release-resources-in-drop]] — cleanup in `Drop`: guards release on every
  exit path
- [[avoid-explicit-drop]] — end borrows with scopes, not scattered `drop()`
  calls
- [[no-raw-pointer-caching]] — a cached `*const` into a growing `Vec` dangles;
  re-resolve from indices

## Iterators and combinators

- [[prefer-iterator-adapters-over-loops]] — combinators say what the pipeline
  does, by default; a loop when it reads better *(contested; note shows both
  positions)*
- [[de-nest-combinator-chains]] — name intermediate stages; don't push domain
  steps off the right edge
- [[implement-std-iterator-trait]] — custom traversal is `Iterator` with `next`,
  never a private iterator interface
- [[implement-iterator-trio-for-collections]] — a collection offers
  `iter`/`iter_mut`/`into_iter` and all three `IntoIterator` impls
- [[treat-option-as-zero-or-one-iterator]] — `Option` as a 0/1 iterator is
  `extend`/`chain` glue; elsewhere `if let` reads better *(contested; note shows
  both positions)*
- [[avoid-intermediate-collections]] — keep the pipeline lazy; `collect` only
  where the collection is actually consumed
- [[reuse-accumulator-in-recursion]] — thread an accumulator through recursive
  calls instead of concatenating fresh vectors on the way back up

## Collections and values

- [[use-cow-to-clone-only-on-write]] — borrow by default; `to_mut()` clones only
  when modification really happens
- [[set-as-map-via-borrow]] — `HashSet` keyed lookup via `Borrow`:
  `contains(&str_key)` without cloning keys into a map
- [[construct-empty-vec-with-new]] — `Vec::new()` for setup, `with_capacity(n)`
  when sized; not `vec![]`
- [[store-values-borrow-at-use-site]] — own in the binding, take `&` where used;
  don't entangle the binding early
- [[populate-structs-in-field-order]] — fill fields in declaration order,
  shorthand where possible

## Designing a function signature

- [[accept-borrowed-types-in-signatures]] — take `&str`/`&[T]`/`&T`, return
  owned: accept the widest type, hand back what you built
- [[let-callers-own-allocations]] — take what you need, borrow the rest; the
  caller supplies the allocation, not your body
- [[mutate-through-mut-references]] — change the caller's data in place through
  `&mut` instead of returning a rebuilt copy
- [[pass-read-write-by-value]] — take `R: Read` / `W: Write` by value; callers
  can still hand in `&mut` sources
- [[generics-minimize-parameter-assumptions]] — bound the capability you use
  (`impl IntoIterator`), not the container you imagined *(contested; note shows
  both positions)*
- [[avoid-monomorphization-at-crate-boundaries]] — keep public faces concrete (a
  generic body recompiles per caller type); funnel generics through a `&mut dyn`
  core *(contested; note shows both positions)*
- [[express-preconditions-in-signature]] — demand the proof in the parameter
  type (`&User`, not `Option<&User>` that swallows `None`)
- [[hide-generic-params-where-possible]] — elision and `impl Trait` hide type
  parameters; lifetimes stay visible
- [[context-parameters-first]] — threaded context goes first; several threads of
  it become one `Ctx`
- [[push-control-flow-to-caller]] — no hidden `if` inside the callee; the call
  site branches
- [[return-values-not-out-params]] — multiple results come back as tuple or
  struct, never through `&mut` out-params
- [[return-intermediate-results]] — hand back the offset/remainder the caller
  plausibly wants; discarding it forces a re-scan
- [[accept-callbacks-as-generic-fn-traits]] — accept `impl Fn`/`FnMut`/`FnOnce`;
  `fn` pointers reject every capturing closure
- [[return-closures-as-impl-fn]] — return `impl Fn`; naming or boxing the type
  is rarely needed
- [[pattern-match-params-in-body]] — destructure tuple/struct params on the
  body's first line; the signature states the type, not the dissection

## Taming argument lists

- [[replace-bool-params-with-named-types]] — `new(Small, Round)` says what
  `new(false, true)` hides
- [[split-function-called-with-literal-bool]] — every caller passes the same
  literal? Split into two functions
- [[config-struct-over-many-params]] — many optional parameters become one
  `Config` struct the caller builds
- [[model-optional-arguments-with-builders-or-options]] — builders or
  `Option<T>` params, not trait-per-arity overloading *(contested; note shows
  both positions)*
- [[model-flag-sets-with-bitflags]] — a set of flags is a bitflags newtype, not
  an enum with discriminant arithmetic

## Constructing values

- [[provide-new-associated-constructors]] — `new()` plus named `from_`/variant
  factories are the public construction surface *(contested; note shows both
  positions)*
- [[prefer-default-over-zero-arg-new]] — a sensible empty value belongs in
  `Default`, not a zero-arg `new` *(contested; note shows both positions)*
- [[implement-default-for-composeable-types]] — `Default` is what makes
  `..Default::default()` and `*_or_default` compose
- [[use-builder-for-complex-construction]] — many optional parts, validation, or
  flavors call for a builder *(contested; note shows both positions)*
- [[builder-setters-consume-self]] — chain with `with_x(self) -> Self`; keep
  `&mut self` builders for non-consuming use *(contested; note shows both
  positions)*
- [[hide-builder-constructor-behind-type-builder]] — `MyType::builder()`, never
  a public `MyTypeBuilder::new()`
- [[simple-factory-function-returns-enum-or-dyn]] — runtime product choice: a
  plain function returning an enum or `Box<dyn Trait>`

## Conversions and operator traits

- [[implement-from-and-tryfrom-not-into]] — implement `From`/`TryFrom` on the
  more specific type; the blanket impls give `Into`/`TryInto`
- [[use-tryfrom-for-fallible-conversions]] — a conversion that can fail is
  `TryFrom`; `From` that panics breaks its contract *(contested; note shows both
  positions)*
- [[implement-fromiterator-and-extend]] — collection-like types implement
  `FromIterator` and `Extend` so `.collect()` and `.extend()` work
- [[derive-common-traits-on-data-types]] — derive `Debug`/`Clone`/comparison
  eagerly on data; `Copy` stops at the resource boundary *(contested; note shows
  both positions)*
- [[overload-operators-only-with-matching-semantics]] — implement `std::ops`
  only where the operator symbol keeps its usual meaning

## Trait design and dispatch

- [[prefer-static-dispatch-trait-objects-when-open]] — static dispatch when
  types are known; `Box<dyn Trait>` for the open set *(contested; note shows
  both positions)*
- [[use-dyn-for-heterogeneous-collections]] — heterogeneous collections need
  `dyn` or an enum; generics are not subclasses
- [[bind-dyn-trait-in-binding-for-stack-dispatch]] — `&mut dyn Trait` on the
  binding gets dynamic dispatch without a heap allocation
- [[keep-public-traits-object-safe]] — keep public traits object-safe
  (dyn-compatible); quarantine generic methods with `where Self: Sized`
- [[avoid-downcasting-trait-objects]] — reaching for `downcast_ref` means the
  trait is missing the behavior *(contested; note shows both positions)*
- [[share-behavior-via-traits-not-struct-hierarchies]] — trait impls share
  behavior; embedded-struct forwarding emulates inheritance and fails Liskov
- [[seal-traits-for-controlled-extension]] — `pub trait Sealed` when downstream
  must not add implementations
- [[grant-capabilities-with-blanket-impls]] — `impl<T: Bound> Trait for T`
  grants a capability to everything that already qualifies
- [[extend-foreign-types-via-extension-traits]] — methods on foreign types come
  from an extension trait, not a free function
- [[bundle-bounds-behind-named-traits]] — a bound list that spans a line becomes
  one named trait with a blanket impl
- [[declare-supertrait-bounds]] — supertraits so every implementation inherits
  the capabilities it needs
- [[model-trait-outputs-as-associated-types]] — one output per implementor means
  an associated type; a generic parameter only for multiple inputs
- [[encode-typestate-in-generic-parameter]] — protocol state in a type-only
  `PhantomData` parameter: illegal calls don't compile

## API surface and future-proofing

- [[keep-struct-fields-private-unless-data-only]] — fields stay private behind
  an invariant; public fields only for genuine data-transfer structs
- [[no-redundant-trait-bounds-on-data-structs]] — don't repeat `Clone`/`Debug`
  as struct bounds; require them where used
- [[hide-return-representation-behind-newtype-or-impl-trait]] — return a newtype
  or `impl Trait`, not `Enumerate<Skip<I>>` *(contested; note shows both
  positions)*
- [[mark-public-types-non-exhaustive]] — `#[non_exhaustive]` when adding fields
  or variants must stay a non-breaking change
- [[keep-published-types-send-sync]] — publish `Send + Sync` types or document
  why not; assert it for raw-pointer wrappers *(contested; note shows both
  positions)*
- [[gate-serde-impls-behind-feature]] — `Serialize`/`Deserialize` behind a
  `serde` feature; never force the dependency on consumers
- [[keep-serde-types-local]] — wire-format types live at the caller's edge; a
  remote API never dictates internal types
- [[expose-prelude-module]] — a `prelude` module re-exports what every user
  needs in one `use`
- [[smart-pointers-no-shadowed-inherent-methods]] — a smart pointer gets no
  inherent method `Deref` would shadow
- [[prefer-methods-over-free-functions]] — when the receiver's state outlives
  the call, it wants a method *(contested; note shows both positions)*
- [[prefer-free-functions-over-doer-objects]] — structs hold state; behavior in
  a `ThingDoer::do_thing()` belongs as a free function *(contested; note shows
  both positions)*

## Rendering GoF patterns: creational

Human-readable counterparts — each GoF (Gang of Four) pattern's OOP origin,
structure, and full verdict — are in [[rust-design-patterns-moc]].

Prior question for all three GoF sections:

- [[skip-gof-patterns-rust-features-cover]] — check whether enums, iterators,
  `Drop`, or closures already cover the pattern before naming it *(contested;
  note shows both positions)*

- [[abstract-factory-via-associated-types]] — a product family is one trait with
  associated types; mixing families then fails to compile

- [[factory-method-as-default-trait-method]] — the algorithm picks *when* to
  create, a trait method picks *what*

- [[rebuild-structures-with-fold-trait]] — rebuild trees through a `fold_*`
  trait; one traversal, operations only state their changes

## Rendering GoF patterns: structural

- [[render-composite-as-trait-object-tree]] — uniform leaves and containers are
  `Vec<Box<dyn Component>>`, `add` takes `impl Component + 'static`
- [[render-adapter-over-local-target-trait]] — the target trait lives in your
  crate and is implemented for the foreign adaptee
- [[split-bridge-only-when-both-dimensions-vary]] — split abstraction from
  implementation only when both hierarchies would explode *(contested; note
  shows both positions)*
- [[render-decorator-as-wrapping-impl]] — cross-cutting behavior wraps another
  impl of the same trait; std I/O stacking is the model
- [[gate-service-with-proxy-same-trait]] — the proxy implements the service's
  own trait, gates, then delegates; clients never change

## Rendering GoF patterns: behavioral

- [[render-strategy-as-trait-or-closure]] — a trait bound or a stored
  `fn`/closure, never an abstract-class hierarchy *(contested; note shows both
  positions)*
- [[use-visitor-only-for-open-type-sets]] — `match` on your enums is the
  default; Visitor earns its keep only on open/foreign sets *(contested; note
  shows both positions)*
- [[render-command-objects-for-deferred-undo]] — deferred, undoable actions are
  objects (or closures) taking context in `execute`
- [[render-observer-as-closure-or-trait-bus]] — a closure registry or a
  `Send + Sync` bus; deregister or hold `Weak` against leaks
- [[prefer-enum-state-machines-over-state-objects]] — a closed machine is enums +
  `match`; `Box<dyn State>` only for open state sets *(contested; note shows
  both positions)*
- [[chain-handlers-only-when-order-is-domain-data]] — a linked handler chain
  only when dispatch order is itself domain data
- [[mediator-owns-components-top-down]] — the mediator owns its components and
  passes itself per call; no `Rc<RefCell<_>>` mesh *(contested; note shows both
  positions)*
- [[render-template-method-as-default-trait-method]] — a default trait method is
  the skeleton; Rust has no super-call, and the fix is contested *(note shows
  both positions)*
- [[snapshot-state-with-serialize]] — a Memento is a `Clone`/`Serialize`
  snapshot; hand-rolled memento types rot
- [[express-problems-as-mini-language]] — when ad-hoc branching recurs, the
  problem wants an interpreter (or a macro)

## Imports and module hygiene

- [[no-glob-imports]] — import items explicitly; globs turn upstream changes
  into mystery name-clashes
- [[mod-rs-declarations-only]] — `mod.rs` declares and re-exports; definitions
  live in the module files
- [[use-self-alias-in-impls]] — `Self` inside `impl` blocks survives renaming
  the type
- [[name-multiline-condition-halves]] — a multi-line condition gets named
  boolean halves, not a detached wrapped guard
- [[inline-single-use-helpers]] — a helper used once is a block, not a function

## Pattern matching

- [[match-exhaustively-on-internal-enums]] — no `_` arm on internal enums: new
  variants should break the build
- [[dereference-explicitly-in-patterns]] — write `*x` in patterns rather than
  borrowing to match
- [[destructure-tuples-not-index]] — name the parts at binding; `.0`/`.1` chains
  hide transposition bugs
- [[tuple-match-decision-tables]] — encode two-input decisions as `match (a, b)`
  rows, not nested matches

## Naming and annotations

- [[name-lifetimes-from-references]] — lifetimes get the reference's role:
  `'db`, `'ctx`, not `'a`
- [[minimal-type-annotations]] — annotate only what inference cannot decide
- [[name-overflow-behavior-explicitly]] — where overflow is plausible, choose
  `checked_`/`saturating_`/`wrapping_` visibly
- [[annotate-must-use-on-discarded-returns]] — `#[must_use]` where ignoring the
  return value is a bug; `#[must_use = "…"]` says why

## Unsafe code policy

- [[contain-unsafe-in-minimal-module]] — confine `unsafe` to the smallest module
  that upholds the invariants; callers meet only the safe façade
- [[document-unsafe-preconditions]] — every `unsafe fn`/block carries the
  `// SAFETY:` contract it depends on; speed alone never justifies `unsafe`
- [[forbid-unsafe-crate-wide]] — `#![forbid(unsafe_code)]` at the root when the
  crate must contain none; enforcement beats review discipline

## Crossing the FFI boundary

The foreign function interface (FFI): calling C from Rust and exposing Rust to
C.

- [[accept-ffi-strings-as-borrowed-cstr]] — turn `*const c_char` into `&CStr`
  inside a minimal `unsafe` block; validate before use
- [[keep-cstring-alive-across-ffi-call]] — bind the `CString` so it outlives the
  call; hand C a `Vec<u8>` when it may write
- [[export-opaque-pointer-apis]] — hand out opaque pointers Rust owns; plain
  caller-owned data crosses as transparent `#[repr(C)]` values
- [[consolidate-exported-types-into-one-wrapper]] — fold related exported
  handles into one wrapper so no cross-type lifetime can be violated in C
- [[map-rust-errors-to-ffi-int-codes]] — error enums become C int codes at the
  boundary, with a description accessor

## Crate structure and lint policy

- [[prefer-small-single-purpose-crates]] — split at reuse boundaries, but weigh
  the dependency hell: two versions of the same crate are incompatible types
- [[keep-lint-policy-out-of-crate-source]] — `-D warnings` belongs in CI; a
  published crate denies *named* lints, never `deny(warnings)` *(contested; note
  shows both positions)*

## Metaprogramming

- [[collapse-boilerplate-with-macro-rules]] — functions first, traits second,
  `macro_rules!` only for repetition the type system cannot abstract

## Performance and async

- [[benchmark-data-structure-choices]] — measure candidates at real sizes; folk
  wisdom guesses wrong
- [[prefer-vec-over-std-linkedlist]] — `Vec`/`VecDeque` by default; `LinkedList`
  only for proven O(1) splice needs
- [[buffer-raw-file-io]] — `BufReader`/`BufWriter` around `File`; raw per-line
  I/O is a syscall per crumb
- [[prefer-format-macro-over-string-push]] — `format!` builds strings; pre-sized
  pushing only once measurement asks for it
- [[keep-await-points-clean]] — never block inside `async`; don't hold `!Send`
  values or thread-locals across `.await`

## Related

- [[rust-idioms]] — the project these notes serve
- [[rust-idioms-ledger]] — the backlog; status of every row, kept or cut
- [[rust-idioms-recipe]] — the contract each note's shape and verification
  follow
- [[software-architecture-moc]] — the corpus one level up: these rules assume an
  application structure; that MOC picks it (dependency arrows, side-effect
  boundaries, topologies), one note per architecture

## References

Not a research note — no external claims of its own; every factual claim lives
in a linked note with its chapter-level `## Sources` citations.
